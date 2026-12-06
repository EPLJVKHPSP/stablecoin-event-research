"""stUSDS execution model: what a purchase on Curve and a redemption from the vault would have paid.

All cash quantities are in USDS. Every figure is conditional on the trades filling at the quoted prices.
"""
import json
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal as D

from .chain import DATA, ENTRY, EXIT, HOURLY, RAY, TARGET, UNIT

POST = datetime.fromisoformat("2026-11-30T14:28:58.231+00:00")
BPS = D(10000)


def load():
    rows = json.loads(DATA.read_text())
    if not rows or any(a["block"] >= b["block"] or a["utc"] >= b["utc"]
                       for a, b in zip(rows, rows[1:])):
        raise ValueError("Expected strictly increasing snapshots")
    return {r["block"]: r for r in rows}


def rpow(x, n):
    """Ray exponentiation with the same rounding as the vault and jug contracts."""
    if x == 0:
        return RAY if n == 0 else 0
    z, half = (x if n % 2 else RAY), RAY // 2
    n //= 2
    while n:
        x = (x * x + half) // RAY
        if n % 2:
            z = (z * x + half) // RAY
        n //= 2
    return z


def capacity_wei(row):
    """Vault spare cash: StUsds.maxWithdraw before the holder-balance cap."""
    v = {k: int(x) for k, x in row["vault"].items()}
    now = int(datetime.fromisoformat(row["utc"]).timestamp())
    rate = rpow(v["duty"], now - v["rho"]) * v["rate"] // RAY if now > v["rho"] else v["rate"]
    return max(0, v["total_supply"] * v["chi"] - (v["art"] * rate + v["due"])) // RAY


def capacity(row):
    return D(capacity_wei(row)) / UNIT


def pool_limit_wei(row):
    """Recompute the stored maxWithdraw(pool): the pool's own balance can bind first."""
    v = row["vault"]
    return min(int(v["pool_shares"]) * int(v["chi"]) // RAY, capacity_wei(row))


def delay_seconds(row):
    return round((datetime.fromisoformat(row["utc"]) - POST).total_seconds())


SIZES_FOUND = ("best", "breakeven")


def purchase(row, size="best"):
    """USDS principal and stUSDS shares for a sizing rule.

    "best" is the budget that maximizes vault-exit profit at the common exit and
    "breakeven" the largest budget that still profits; both come from an on-chain search.
    "target" buys 50,000 shares. An integer selects one of the fixed USDS budgets.
    """
    if size in SIZES_FOUND:
        item = row.get("sizing", {}).get(size)
        if item is None or not profitable(row):
            raise ValueError("No profitable size at this entry")
        return D(item["budget"]), D(item["shares"]) / UNIT
    if size == "target":
        target = row["target"]
        if not int(target["shares_at_cent_less"]) < TARGET * UNIT <= int(target["shares"]):
            raise ValueError("Invalid target bracket")
        return D(target["cost_cents"]) / 100, D(TARGET)
    if str(size) not in row["shares"]:
        raise ValueError("No quote for that size")
    return D(size), D(row["shares"][str(size)]) / UNIT


def profitable(row):
    return "breakeven" in row.get("sizing", {})


def discount(row, size="best"):
    principal, shares = purchase(row, size)
    return 1 - principal / (shares * D(row["nav"]) / UNIT)


@dataclass(frozen=True)
class Trade:
    shares: D
    proceeds: D
    principal: D
    interest: D
    costs: D
    gross: D  # Proceeds before the hypothetical haircut

    @property
    def pnl(self):
        return self.proceeds - self.principal - self.interest - self.costs

    @property
    def return_bps(self):
        return BPS * self.pnl / self.principal


def replay(entry, exit_row, size="best", *, route="vault", haircut_bps=0, friction_bps=0,
           fixed_cost=0, borrow=True):
    """Stress realized proceeds separately from incremental costs on principal."""
    if entry["block"] >= exit_row["block"]:
        raise ValueError("Exit must follow entry")
    if not (0 <= haircut_bps <= BPS and friction_bps >= 0 and fixed_cost >= 0):
        raise ValueError("Invalid scenario inputs")
    if size in SIZES_FOUND and exit_row["block"] != EXIT:
        raise ValueError("Sizes were searched for the common exit only")
    principal, shares = purchase(entry, size)
    if route == "vault":
        gross = shares * D(exit_row["nav"]) / UNIT
        if gross > capacity(exit_row):
            raise ValueError("Insufficient observed withdrawal capacity")
    elif route == "curve":
        if (exit_row["block"] != EXIT or size in SIZES_FOUND
                or (size != "target" and entry["block"] != ENTRY)):
            raise ValueError("Missing reverse quote for this pair of blocks")
        sale = exit_row["target"]["sale"] if size == "target" else entry["resale_at_exit"][str(size)]
        gross = D(sale) / UNIT
    else:
        raise ValueError("Unknown exit route")
    interest = principal * (D(exit_row["debt_index"]) / D(entry["debt_index"]) - 1) if borrow else D(0)
    costs = D(str(fixed_cost)) + principal * D(str(friction_bps)) / BPS
    return Trade(shares, gross * (1 - D(str(haircut_bps)) / BPS), principal, interest, costs, gross)


def attribution(entry, exit_row, size="best", **scenario):
    """Split modeled P&L into discount, NAV accrual, exit spread, haircut, interest and costs."""
    t = replay(entry, exit_row, size, **scenario)
    at_entry = t.shares * D(entry["nav"]) / UNIT
    at_exit = t.shares * D(exit_row["nav"]) / UNIT
    return dict(discount=at_entry - t.principal, accrual=at_exit - at_entry,
                exit_spread=t.gross - at_exit, haircut=t.proceeds - t.gross,
                interest=-t.interest, costs=-t.costs)


def hurdle(gain, loss):
    """Minimum success probability in a two-outcome thought experiment."""
    if not gain > 0 > loss:
        raise ValueError("Expected one gain and one loss")
    return -loss / (gain - loss)


def load_hourly():
    return json.loads(HOURLY.read_text())


def hourly_trade(row, size, exit_row):
    """Profit and discount for a fixed USDS budget bought at an hourly row and redeemed at the exit."""
    shares = D(row["shares"][str(size)]) / UNIT
    pnl = shares * D(exit_row["nav"]) / UNIT - size * D(exit_row["debt_index"]) / D(row["debt_index"])
    return pnl, 1 - size / (shares * D(row["nav"]) / UNIT)


def best_hour(hourly, size, exit_row, after=None):
    """The hourly entry with the highest profit, optionally only at or after a UTC time."""
    rows = [r for r in hourly if after is None or r["utc"] >= after]
    row = max(rows, key=lambda r: hourly_trade(r, size, exit_row)[0])
    return row, *hourly_trade(row, size, exit_row)
