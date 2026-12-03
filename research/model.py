"""Conditional execution model. All cash quantities are in USDS."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal as D
import json

from .chain import DATA, ENTRY, EXIT, TARGET, UNIT

POST = datetime.fromisoformat("2026-11-30T14:28:58.231+00:00")
BPS = D(10000)


def load():
    rows = json.loads(DATA.read_text())
    if not rows or any(a["block"] >= b["block"] or a["utc"] >= b["utc"]
                       for a, b in zip(rows, rows[1:])):
        raise ValueError("Expected strictly increasing snapshots")
    return {r["block"]: r for r in rows}


def delay_seconds(row):
    return round((datetime.fromisoformat(row["utc"]) - POST).total_seconds())


def purchase(row, size=None):
    """Default to fixed shares. An explicit size selects a USDS budget instead."""
    if size is None:
        target = row["target"]
        if not int(target["shares_at_cent_less"]) < TARGET * UNIT <= int(target["shares"]):
            raise ValueError("Invalid target bracket")
        return D(target["cost_cents"]) / 100, D(TARGET)
    if str(size) not in row["shares"]:
        raise ValueError("No quote for that size")
    return D(size), D(row["shares"][str(size)]) / UNIT


def discount(row, size=None):
    principal, shares = purchase(row, size)
    return 1 - principal / (shares * D(row["nav"]) / UNIT)


@dataclass(frozen=True)
class Trade:
    shares: D
    proceeds: D
    principal: D
    interest: D
    costs: D

    @property
    def pnl(self):
        return self.proceeds - self.principal - self.interest - self.costs

    @property
    def return_bps(self):
        return BPS * self.pnl / self.principal


def replay(entry, exit_row, size=None, *, route="vault", haircut_bps=0, friction_bps=0,
           fixed_cost=0, borrow=True):
    """Stress realized proceeds separately from incremental costs on principal."""
    if entry["block"] >= exit_row["block"]:
        raise ValueError("Exit must follow entry")
    if not (0 <= haircut_bps <= BPS and friction_bps >= 0 and fixed_cost >= 0):
        raise ValueError("Invalid scenario inputs")
    principal, shares = purchase(entry, size)
    if route == "vault":
        gross = shares * D(exit_row["nav"]) / UNIT
        if gross > D(exit_row["max_withdraw"]) / UNIT:
            raise ValueError("Insufficient observed withdrawal capacity")
    elif route == "curve":
        if exit_row["block"] != EXIT or (size is not None and entry["block"] != ENTRY):
            raise ValueError("Missing reverse quote for this pair of blocks")
        sale = exit_row["target"]["sale"] if size is None else entry["resale_at_exit"][str(size)]
        gross = D(sale) / UNIT
    else:
        raise ValueError("Unknown exit route")
    interest = principal * (D(exit_row["debt_index"]) / D(entry["debt_index"]) - 1) if borrow else D(0)
    costs = D(str(fixed_cost)) + principal * D(str(friction_bps)) / BPS
    return Trade(shares, gross * (1 - D(str(haircut_bps)) / BPS), principal, interest, costs)


def hurdle(gain, loss):
    """Minimum success probability in a two-outcome thought experiment."""
    if not gain > 0 > loss:
        raise ValueError("Expected one gain and one loss")
    return -loss / (gain - loss)
