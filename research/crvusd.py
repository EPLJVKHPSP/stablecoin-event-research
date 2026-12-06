"""crvUSD below-peg events: hourly prices, pressure-point signals and the largest profitable trade.

    python3 -m research.crvusd --collect   # collect everything from scratch
    python3 -m research.crvusd --extend    # keep the event windows; redo trades, timing, spot checks, snapshot
    python3 -m research.crvusd --verify    # recheck a sample of everything against the archive

Everything below the "Offline analysis" line reads data/crvusd.json only.
"""
import argparse
import json

from .chain import (BALANCES, COINS, DECIMALS, DEBT_INDEX, GET_DY, HOUR, PRICE_ORACLE, ROOT, address, batch,
                    block_at, call, headers, latest, uint, utc)
from .sizing import search

DATA = ROOT / "data" / "crvusd.json"
FACTORY = "0xC9332fdCB1C491Dcc683bAe86Fe3cb70360738BC"  # crvUSD ControllerFactory
POOLS = {  # PegKeeper pools traded here: coin 0 is the 6-decimal stablecoin, coin 1 is crvUSD
    "USDC": "0x4DEcE678ceceb27446b35C672dC7d61F30bAD69E",
    "USDT": "0x390f3595bCa2Df7d23783dFd126427CCeb997BF4",
}
ALL_POOLS = dict(POOLS, **{  # Every PegKeeper pool, for the current snapshot
    "pyUSD": "0x625E92624Bc2D88619ACCc1788365A69767f6200",
    "frxUSD": "0x13e12BB0E6A2f1A3d6901a59a9d585e89A6243e1",
})
AAVE = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2"
STABLES = {  # The stablecoin borrowed on Aave to buy in each pool
    "USDC": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
    "USDT": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
}
WBTC = "0x2260fac5e5542a773aa44fbcfedf7c193bc2c599"
WETH = "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"
WAD, MICRO = 10**18, 10**6
YEAR = 365 * 86400

# crvUSD controller, AMM, monetary-policy and PegKeeper selectors
N_COLLATERALS = "12397fa1"
CONTROLLERS = "e94b0dd2"
AMMS = "86a8cdbc"
TOTAL_DEBT = "31dc3ca8"
RATE = "2c4e722e"
COLLATERAL_TOKEN = "2621db2f"
MONETARY_POLICY = "adfae4ce"
PEG_KEEPERS = "f6235138"
KEEPER_DEBT = "0dca59c1"

# Windows open about a week before each known shock so that leading signals are visible.
EVENTS = [
    dict(name="2023-08 Vyper exploit", start="2023-07-23", end="2023-08-06"),
    dict(name="2024-06 UwU Lend liquidations", start="2024-06-03", end="2024-06-17"),
    dict(name="2025-06 Resupply exploit", start="2025-06-19", end="2025-07-01"),
    dict(name="2026-02 pressure", start="2026-01-24", end="2026-02-14"),
    dict(name="2026-10 USDC-pool dip", start="2026-10-22", end="2026-11-01"),
]
SPOT_CHECKS = [  # Short windows read every few minutes, to catch wicks the hourly readings miss
    dict(name="2025-06-26 Resupply exploit", start="2025-06-25T18:00:00+00:00",
         end="2025-06-27T06:00:00+00:00", step=25),
    dict(name="2025-12-05 CoinMarketCap all-time low", start="2025-12-04T00:00:00+00:00",
         end="2025-12-06T12:00:00+00:00", step=25),
    dict(name="2026-10-29 USDC-pool dip", start="2026-10-29T20:30:00+00:00",
         end="2026-10-29T22:30:00+00:00", step=15),
]
CLAIMS = {  # What each spot check tests, with the source that made the claim
    "2025-06-26 Resupply exploit": "Pharos case study: crvUSD fell to roughly $0.968, a ~3.2% deviation",
    "2025-12-05 CoinMarketCap all-time low": "CoinMarketCap all-time low of $0.9547 on 5 Dec 2025 (read 6 Dec 2026)",
    "2026-10-29 USDC-pool dip": "Hourly readings show a dip in the crvUSD/USDC pool on 29 Oct 2026",
}
SIGNAL_EVERY = 6     # Signals on every sixth hourly price
SPOT = 10_000        # crvUSD sold to read the price
ENTRY_BELOW = 0.99   # Rule: buy at the first hourly reading at least 1% below peg
EXIT_ABOVE = 0.9975  # Rule: sell at the first later reading within 0.25% of peg
UPPER = 50_000_000   # Size search ceiling, in stablecoin units
STEP = 1000          # Stablecoin units either side of the best budget
SIZES = (300_000, 500_000, 1_000_000)  # Fixed budgets for the timing scan
HEADLINE = 1_000_000  # The README trade
HEADLINE_POOL = "USDT"
HORIZON = 72  # Hours ahead in which a 1% drop counts as following a signal reading


# --- Archive reads ---

def buy_quotes(points, pool):
    """crvUSD wei received for each (block, whole-stablecoin budget)."""
    out = []
    for k in range(0, len(points), 20):
        chunk = points[k:k + 20]
        out += [uint(v) for v in batch(*(call(b, pool, GET_DY, 0, 1, budget * MICRO) for b, budget in chunk))]
    return out


def prices(blocks):
    """Stablecoin received for selling SPOT crvUSD in each traded pool, at each block."""
    rows = []
    for k in range(0, len(blocks), 10):
        chunk = blocks[k:k + 10]
        out = batch(*(call(b, POOLS[name], GET_DY, 1, 0, SPOT * WAD) for b in chunk for name in POOLS))
        for i, b in enumerate(chunk):
            rows.append(dict(block=b, **{name.lower(): str(uint(out[2 * i + j])) for j, name in enumerate(POOLS)}))
    return rows


def signals(block):
    """Pressure points: PegKeeper inventory, borrow rates, debt, pool balances and collateral prices."""
    n = uint(batch(call(block, FACTORY, N_COLLATERALS))[0])
    out = batch(*([call(block, FACTORY, CONTROLLERS, i) for i in range(n)] +
                  [call(block, FACTORY, AMMS, i) for i in range(n)] +
                  [call(block, FACTORY, TOTAL_DEBT)]))
    controllers, amms, total = [address(v) for v in out[:n]], [address(v) for v in out[n:2 * n]], uint(out[-1])
    out = batch(*([call(block, c, TOTAL_DEBT) for c in controllers] +
                  [call(block, a, RATE) for a in amms] +
                  [call(block, a, PRICE_ORACLE) for a in amms] +
                  [call(block, c, COLLATERAL_TOKEN) for c in controllers] +
                  [call(block, controllers[0], MONETARY_POLICY)]))
    debts = [uint(v) for v in out[:n]]
    rates = [uint(v) for v in out[n:2 * n]]
    oracles = [uint(v) for v in out[2 * n:3 * n]]
    collateral = [address(v) for v in out[3 * n:4 * n]]
    policy = address(out[-1])
    keepers = []
    for value in batch(*(call(block, policy, PEG_KEEPERS, i) for i in range(8)), reverts=True):
        if value is None or int(value, 16) == 0:  # The list ends at the first revert or zero address
            break
        keepers.append(address(value))
    keeper_debt = [uint(v) for v in batch(*(call(block, k, KEEPER_DEBT) for k in keepers))] if keepers else []
    balances = batch(*(call(block, POOLS[name], BALANCES, i) for name in POOLS for i in (0, 1)))
    return dict(
        block=block, total_debt=str(total), keepers=keepers, keeper_debt=[str(d) for d in keeper_debt],
        markets=[dict(collateral=c, debt=str(d), rate=str(r), oracle=str(o))
                 for c, d, r, o in zip(collateral, debts, rates, oracles, strict=True)],
        pools={name: [str(uint(balances[2 * j])), str(uint(balances[2 * j + 1]))] for j, name in enumerate(POOLS)},
    )


def index(block, pool):
    """Aave V3 variable-debt index for the stablecoin that funds a purchase in this pool."""
    return uint(batch(call(block, AAVE, DEBT_INDEX, int(STABLES[pool], 16)))[0])


def pnl(budget, proceeds, index0, index1):
    """Exact P&L sign in 1e-6 stablecoin x index units: proceeds minus principal grown at Aave's rate."""
    return proceeds * index0 - budget * MICRO * index1


def trades(episodes, pool_name):
    """Best and break-even budgets in one pool for every (entry, exit, index0, index1)."""
    pool = POOLS[pool_name]
    cache = {}

    def proceeds(points):
        need = [p for p in points if p not in cache]
        bought = buy_quotes([(episodes[i][0], b) for i, b in need], pool)
        sold = []
        for k in range(0, len(need), 20):
            chunk = zip(need[k:k + 20], bought[k:k + 20])
            sold += [uint(v) for v in batch(*(call(episodes[i][1], pool, GET_DY, 1, 0, c) for (i, _), c in chunk))]
        cache.update({p: (c, s) for p, c, s in zip(need, bought, sold, strict=True)})
        return [cache[p] for p in points]

    def evaluate(points):
        return [pnl(b, s, episodes[i][2], episodes[i][3]) for (i, b), (_, s) in zip(points, proceeds(points))]

    result = []
    for i, (best, edge) in enumerate(search(len(episodes), evaluate, UPPER)):
        below = max(1, best - STEP)
        probe = [(i, below), (i, best), (i, best + STEP)] + ([(i, edge), (i, edge + 1)] if edge is not None else [])
        q = dict(zip(probe, proceeds(probe)))

        def pick(budget):
            crvusd, received = q[(i, budget)]
            return dict(budget=budget, crvusd=str(crvusd), proceeds=str(received))

        item = dict(best=pick(best), best_minus=pick(below), best_plus=pick(best + STEP))
        if edge is not None:
            item.update(breakeven=pick(edge), breakeven_next=pick(edge + 1))
        result.append(item)
    return result


def traded(events):
    return [e for e in events if "trade" in e]


def search_inputs(events, pool):
    return [(e["trade"]["entry"], e["trade"]["exit"], int(e["trade"]["pools"][pool]["index0"]),
             int(e["trade"]["pools"][pool]["index1"])) for e in events]


def search_trades(events):
    """Fill each traded event with the size search in every pool."""
    events = traded(events)
    for name in POOLS:
        for e in events:
            t = e["trade"]
            t.setdefault("pools", {})[name] = dict(index0=str(index(t["entry"], name)),
                                                    index1=str(index(t["exit"], name)))
        for e, found in zip(events, trades(search_inputs(events, name), name), strict=True):
            e["trade"]["pools"][name].update(found)


def timing_row(block, exit_block):
    """Round-trip quotes at fixed sizes for an entry at block and the rule's exit, in every pool."""
    row = dict(block=block)
    for name, pool in POOLS.items():
        bought = [uint(v) for v in batch(*(call(block, pool, GET_DY, 0, 1, s * MICRO) for s in SIZES))]
        sold = [uint(v) for v in batch(*(call(exit_block, pool, GET_DY, 1, 0, c) for c in bought))]
        row[name] = dict(index=str(index(block, name)),
                         **{str(s): dict(crvusd=str(c), proceeds=str(p)) for s, c, p in zip(SIZES, bought, sold)})
    return row


def timing(event):
    """Every hourly entry before the rule's exit, so the best moment can be read in hindsight."""
    exit_block = event["trade"]["exit"]
    return [dict(timing_row(s["block"], exit_block), utc=s["utc"])
            for s in event["samples"] if s["block"] < exit_block]


def spot_check(check):
    """Readings every few minutes in both traded pools across a short window."""
    start, end = block_at(check["start"]), block_at(check["end"])
    samples = prices(list(range(start, end + 1, check["step"])))
    lows = {p: min(samples, key=lambda r: price(r, p))["block"] for p in ("usdc", "usdt")}
    times = headers(sorted({start, end, *lows.values()}))
    return dict(check, start_block=start, end_block=end, start_utc=utc(times[start]), end_utc=utc(times[end]),
                samples=samples, low_utc={p: utc(times[b]) for p, b in lows.items()})


def snapshot_now(block):
    """Sale prices at SPOT and HEADLINE crvUSD in every PegKeeper pool, plus the signals."""
    pools = {}
    for name, pool in ALL_POOLS.items():
        coin = address(batch(call(block, pool, COINS, 0))[0])
        decimals = uint(batch(call(block, coin, DECIMALS))[0])
        out = batch(*(call(block, pool, GET_DY, 1, 0, a * WAD) for a in (SPOT, HEADLINE)))
        pools[name] = dict(pool=pool, decimals=decimals, spot=str(uint(out[0])), headline=str(uint(out[1])))
    return dict(block=block, utc=utc(headers([block])[block]), pools=pools, signals=signals(block))


def collect_event(event):
    """Hourly prices and six-hourly signals across one window, and the rule's trade if it fired."""
    start = block_at(event["start"] + "T00:00:00+00:00")
    end = block_at(event["end"] + "T00:00:00+00:00")
    blocks = list(range(start, end + 1, HOUR))
    times = headers(blocks)
    samples = [dict(s, utc=utc(times[s["block"]])) for s in prices(blocks)]
    marks = []
    for s in samples[::SIGNAL_EVERY]:
        marks.append(dict(signals(s["block"]), utc=s["utc"]))
        print(f"  signals {s['utc'][:16]}", flush=True)
    record = dict(name=event["name"], start=event["start"], end=event["end"], samples=samples, signals=marks)
    found = episode(samples)
    if found:
        record["trade"] = dict(entry=found[0], exit=found[1])
    return record


def collect():
    events = []
    for event in EVENTS:
        print(event["name"], flush=True)
        events.append(collect_event(event))
    extend(dict(events=events))


def extend(data):
    """Trade searches, hourly timing, spot checks and the current snapshot on top of the event windows."""
    for e in traded(data["events"]):
        e["trade"] = dict(entry=e["trade"]["entry"], exit=e["trade"]["exit"])
    search_trades(data["events"])
    for e in traded(data["events"]):
        print(f"timing {e['name']}", flush=True)
        e["timing"] = timing(e)
    data["spot_checks"] = []
    for check in SPOT_CHECKS:
        print(f"spot check {check['name']}", flush=True)
        data["spot_checks"].append(spot_check(check))
    data["now"] = snapshot_now(latest())
    DATA.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def without_time(row):
    return {k: v for k, v in row.items() if k != "utc"}


def verify():
    """Reread a sample of every stored reading, and rerun every trade search, against the archive."""
    data = load()
    for e in data["events"]:
        for s in e["samples"][::24]:
            if prices([s["block"]])[0] != without_time(s):
                raise ValueError(f"Price mismatch at {s['block']}")
        for sig in e["signals"][::4]:
            if signals(sig["block"]) != without_time(sig):
                raise ValueError(f"Signal mismatch at {sig['block']}")
        for row in e.get("timing", [])[::12]:
            if timing_row(row["block"], e["trade"]["exit"]) != without_time(row):
                raise ValueError(f"Timing mismatch at {row['block']}")
        print(f"{e['name']} readings match the archive", flush=True)
    events = traded(data["events"])
    for name in POOLS:
        for e, found in zip(events, trades(search_inputs(events, name), name), strict=True):
            if any(e["trade"]["pools"][name][k] != v for k, v in found.items()):
                raise ValueError(f"Trade search differs for {e['name']} in {name}")
            print(f"{e['name']} {name} trade matches the archive", flush=True)
    for check in data["spot_checks"]:
        lows = {min(check["samples"], key=lambda r: price(r, p))["block"] for p in ("usdc", "usdt")}
        for s in check["samples"][::50] + [r for r in check["samples"] if r["block"] in lows]:
            if prices([s["block"]])[0] != s:
                raise ValueError(f"Spot check mismatch at {s['block']}")
        print(f"{check['name']} matches the archive", flush=True)
    if snapshot_now(data["now"]["block"]) != data["now"]:
        raise ValueError("Current snapshot differs from the archive")
    print("current snapshot matches the archive", flush=True)


# --- Offline analysis ---

def load():
    return json.loads(DATA.read_text())


def price(row, pool="usdc"):
    return int(row[pool]) / MICRO / SPOT


def episode(samples):
    """Entry and exit blocks under the fixed rule, or None when the price never fell 1%."""
    entry = next((s for s in samples if price(s) <= ENTRY_BELOW), None)
    if entry is None:
        return None
    exit_row = next((s for s in samples if s["block"] > entry["block"] and price(s) >= EXIT_ABOVE), None)
    return (entry["block"], exit_row["block"]) if exit_row else None


def keeper_debt(sig):
    return sum(int(d) for d in sig["keeper_debt"]) / WAD


def crvusd_share(sig, pool="USDC"):
    stable, crv = (int(x) for x in sig["pools"][pool])
    return crv / (crv + stable * 10**12)


def borrow_apr(sig):
    """Debt-weighted borrow rate across mint markets."""
    debt = [int(m["debt"]) for m in sig["markets"]]
    rate = [int(m["rate"]) / WAD * YEAR for m in sig["markets"]]
    return sum(d * r for d, r in zip(debt, rate)) / sum(debt) if sum(debt) else 0.0


def oracle(sig, token):
    found = [int(m["oracle"]) / WAD for m in sig["markets"] if m["collateral"].lower() == token]
    return found[0] if found else None


def trade_pnl(trade, pool, size):
    """Stablecoin profit after Aave interest for a searched size ("best" or "breakeven") in one pool."""
    t = trade["pools"][pool]
    return int(t[size]["proceeds"]) / MICRO - t[size]["budget"] * int(t["index1"]) / int(t["index0"])


def timing_pnl(row, trade, pool, size):
    """Profit of a fixed budget bought at an hourly row and sold at the rule's exit."""
    q = row[pool][str(size)]
    return int(q["proceeds"]) / MICRO - size * int(trade["pools"][pool]["index1"]) / int(row[pool]["index"])


def rule_row(event):
    return next(r for r in event["timing"] if r["block"] == event["trade"]["entry"])


def headline(event):
    """The README trade: the fixed budget, in the headline pool, at the rule's entry."""
    return timing_pnl(rule_row(event), event["trade"], HEADLINE_POOL, HEADLINE)


def best_timing(event, pool, size):
    row = max(event["timing"], key=lambda r: timing_pnl(r, event["trade"], pool, size))
    return row, timing_pnl(row, event["trade"], pool, size)


def summary(event):
    samples = event["samples"]
    low = min(samples, key=price)
    below = [s for s in samples if price(s) <= ENTRY_BELOW]
    out = dict(name=event["name"], low=price(low), low_utc=low["utc"],
               high=max(price(s) for s in samples), hours_below=len(below))
    if "trade" in event:
        t = event["trade"]
        when = {s["block"]: s["utc"] for s in samples}
        out.update(entry_utc=when[t["entry"]], exit_utc=when[t["exit"]], headline=headline(event))
        for pool in POOLS:
            out[pool] = dict(best=t["pools"][pool]["best"]["budget"], best_pnl=trade_pnl(t, pool, "best"),
                             ceiling=t["pools"][pool].get("breakeven", {}).get("budget"))
    return out


def spot_low(check, pool):
    row = min(check["samples"], key=lambda r: price(r, pool))
    return price(row, pool), check["low_utc"][pool]


def now_rows(now):
    rows = []
    for name, p in now["pools"].items():
        scale = 10 ** p["decimals"]
        rows.append(dict(pool=name, spot=int(p["spot"]) / scale / SPOT,
                         headline=int(p["headline"]) / scale / HEADLINE))
    return rows


def readings(event, hours_before=(168, 72, 24, 0)):
    """Signal readings at fixed lead times before the rule's entry, or before the low if no entry."""
    anchor = event["trade"]["entry"] if "trade" in event else min(event["samples"], key=price)["block"]
    rows = []
    for h in hours_before:
        sig = min(event["signals"], key=lambda s: abs(s["block"] - (anchor - h * HOUR)))
        rows.append(dict(hours=h, utc=sig["utc"], keepers=keeper_debt(sig), share=crvusd_share(sig),
                         apr=borrow_apr(sig), debt=int(sig["total_debt"]) / WAD,
                         btc=oracle(sig, WBTC), eth=oracle(sig, WETH)))
    return rows


RULES = [  # Candidate watch triggers, read every six hours
    ("PegKeepers empty", lambda g: keeper_debt(g) < 1000),
    ("USDC pool at least 75% crvUSD", lambda g: crvusd_share(g) >= 0.75),
    ("Debt-weighted borrow rate at least 10%", lambda g: borrow_apr(g) >= 0.10),
    ("PegKeepers empty and pool at least 75% crvUSD",
     lambda g: keeper_debt(g) < 1000 and crvusd_share(g) >= 0.75),
]


def rule_stats(events, rule):
    """Readings, firings, firings followed by a 1% drop, drops with no firing, and events fired in."""
    out = dict(readings=0, fired=0, followed=0, missed=0, events=[])
    for e in events:
        for sig in e["signals"]:
            ahead = [price(s) for s in e["samples"] if sig["block"] < s["block"] <= sig["block"] + HORIZON * HOUR]
            if not ahead:
                continue
            drop = min(ahead) <= ENTRY_BELOW
            out["readings"] += 1
            if rule(sig):
                out["fired"] += 1
                out["followed"] += drop
                if e["name"] not in out["events"]:
                    out["events"].append(e["name"])
            elif drop:
                out["missed"] += 1
    return out


def report(data):
    events = data["events"]
    lines = [
        "# crvUSD: below-peg events and the signals before them",
        "",
        "Every figure comes from Ethereum archive reads in [data/crvusd.json](../data/crvusd.json). "
        f"Price is the USDC received for selling {SPOT:,} crvUSD in the crvUSD/USDC PegKeeper pool, read about "
        "every hour. Signals are read about every six hours. Each window opens about a week before the shock.",
        "",
        "## Events",
        "",
        f"Trade rule, fixed in advance: buy at the first hourly reading at or below {ENTRY_BELOW}, sell at the "
        f"first later reading at or above {EXIT_ABOVE}, both in the same pool, with the purchase financed at "
        f"Aave's rate for the stablecoin spent. The headline trade spends {HEADLINE:,} {HEADLINE_POOL}. "
        "The size search finds the budget with the highest profit and the largest budget that still breaks even.",
        "",
        f"| Event | Low | Low at (UTC) | High | Hours at or below {ENTRY_BELOW} | Entry → exit (UTC) "
        f"| {HEADLINE:,} {HEADLINE_POOL} | Best budget, USDT pool | Best budget, USDC pool |",
        "|:---|---:|:---|---:|---:|:---|---:|---:|---:|",
    ]
    for e in events:
        s = summary(e)
        if "headline" in s:
            pools = " | ".join(f"{s[p]['best']:,} → {s[p]['best_pnl']:+,.2f} (up to {s[p]['ceiling']:,})"
                               for p in ("USDT", "USDC"))
            trade = f"{s['entry_utc'][:16]} → {s['exit_utc'][:16]} | {s['headline']:+,.2f} | {pools}"
        else:
            trade = "no entry | | |"
        lines.append(f"| {s['name']} | {s['low']:.4f} | {s['low_utc'][:16]} | {s['high']:.4f} | "
                     f"{s['hours_below']:.0f} | {trade} |")
    for e in traded(events):
        lines += [
            "",
            f"## {e['name']}: best entry time in hindsight",
            "",
            "Every hourly entry before the rule's exit, sold at that exit. The best hour is an upper bound "
            "that no rule could be sure to hit.",
            "",
            "| Pool | Budget | Rule entry profit | Best hour (UTC) | Best-hour profit |",
            "|:---|---:|---:|:---|---:|",
        ]
        for pool in POOLS:
            for size in SIZES:
                row, best = best_timing(e, pool, size)
                lines.append(f"| {pool} | {size:,} | {timing_pnl(rule_row(e), e['trade'], pool, size):+,.2f} | "
                             f"{row['utc'][:16]} | {best:+,.2f} |")
    lines += [
        "",
        "## Spot checks",
        "",
        "Short windows read every few minutes in both main PegKeeper pools, to test claims the hourly "
        "readings cannot settle.",
        "",
        "| Claim | Window (UTC) | Readings | Lowest, USDC pool | Lowest, USDT pool |",
        "|:---|:---|---:|:---|:---|",
    ]
    for c in data["spot_checks"]:
        (usdc, usdc_at), (usdt, usdt_at) = spot_low(c, "usdc"), spot_low(c, "usdt")
        lines.append(f"| {CLAIMS[c['name']]} | {c['start_utc'][:16]} → {c['end_utc'][:16]} | {len(c['samples'])} | "
                     f"{usdc:.4f} at {usdc_at[:16]} | {usdt:.4f} at {usdt_at[:16]} |")
    now = data["now"]
    sig = now["signals"]
    lines += [
        "",
        f"## Now: {now['utc'][:16]} UTC, block {now['block']:,}",
        "",
        f"PegKeeper crvUSD: {keeper_debt(sig):,.0f}. USDC pool crvUSD share: {crvusd_share(sig):.0%}. "
        f"USDT pool crvUSD share: {crvusd_share(sig, 'USDT'):.0%}. Borrow rate: {borrow_apr(sig):.1%}.",
        "",
        f"| PegKeeper pool | Per crvUSD selling {SPOT:,} | Per crvUSD selling {HEADLINE:,} |",
        "|:---|---:|---:|",
    ]
    for r in now_rows(now):
        lines.append(f"| {r['pool']} | {r['spot']:.4f} | {r['headline']:.4f} |")
    lines += [
        "",
        "## Signals before each event",
        "",
        "Readings at fixed lead times before the rule's entry, or before the window's lowest price when the "
        "rule never entered. PegKeepers defend a below-peg price only by withdrawing crvUSD they deposited "
        "earlier, so an empty PegKeeper has nothing left to defend with.",
        "",
        "| Event | Hours before | UTC | PegKeeper crvUSD | USDC pool crvUSD share | Borrow rate | "
        "Total debt (crvUSD) | BTC | ETH |",
        "|:---|---:|:---|---:|---:|---:|---:|---:|---:|",
    ]
    for e in events:
        for r in readings(e):
            lines.append(f"| {e['name']} | {r['hours']} | {r['utc'][:16]} | {r['keepers']:,.0f} | {r['share']:.0%} | "
                         f"{r['apr']:.1%} | {r['debt']:,.0f} | {r['btc'] or 0:,.0f} | {r['eth'] or 0:,.0f} |")
    lines += [
        "",
        "## Candidate watch triggers",
        "",
        f"A firing counts as followed when the price reaches {ENTRY_BELOW} or lower within {HORIZON} hours. "
        "Readings inside one event are not independent, so the followed count mostly reflects a single episode.",
        "",
        "| Trigger | Readings | Fired | Followed by a 1% drop | Drops with no firing | Events where it fired |",
        "|:---|---:|---:|---:|---:|:---|",
    ]
    for name, rule in RULES:
        r = rule_stats(events, rule)
        lines.append(f"| {name} | {r['readings']} | {r['fired']} | {r['followed']} | {r['missed']} | "
                     f"{', '.join(r['events']) or 'none'} |")
    feb = next(e for e in events if e["name"].startswith("2026-02"))
    entry = feb["trade"]["entry"]
    lines += [
        "",
        "## February 2026, reading by reading",
        "",
        "| UTC | PegKeeper crvUSD | USDC pool crvUSD share | Borrow rate | Price |",
        "|:---|---:|---:|---:|---:|",
    ]
    for g in feb["signals"]:
        if entry - 96 * HOUR <= g["block"] <= entry + 48 * HOUR:
            p = next(price(s) for s in feb["samples"] if s["block"] >= g["block"])
            lines.append(f"| {g['utc'][:16]} | {keeper_debt(g):,.0f} | {crvusd_share(g):.0%} | "
                         f"{borrow_apr(g):.1%} | {p:.4f} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--collect", action="store_true", help="Collect everything from scratch")
    parser.add_argument("--extend", action="store_true",
                        help="Keep the event windows; redo trades, timing, spot checks and the snapshot")
    parser.add_argument("--verify", action="store_true", help="Recheck a sample of everything against the archive")
    args = parser.parse_args()
    if args.collect:
        collect()
    elif args.extend:
        extend(load())
    elif args.verify:
        verify()
    else:
        parser.print_help()
