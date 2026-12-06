"""Yield Basis WETH pool (yb-WETH): what its advertised APR measured, with and without impermanent loss.

    python3 -m research.yb --collect          # hourly archive readings from 20 September
    python3 -m research.yb --collect-llama    # DeFiLlama's daily APR series for the same pool
    python3 -m research.yb --verify           # recheck every 48th reading against the archive
    python3 -m research.yb --report           # print the tables

Yield Basis market 10 holds WETH in a leveraged Curve WETH/crvUSD pool. Unstaked holders keep the pool's
trading fees, which show up as growth in `pricePerShare` (WETH per yb-WETH). DeFiLlama's APR for the
unstaked pool is that growth over seven days, compounded to a year. The hourly readings rebuild that APR,
split it into fees and impermanent loss, and follow a buyer who entered when it was high.
"""
import argparse
import json
import math
from datetime import datetime, timezone

from .chain import (BALANCE_OF, BALANCES, DAY, HOUR, PRICE_ORACLE, ROOT, TOTAL_SUPPLY, batch, block_at, call, get,
                    headers, latest, uint, utc)

DATA = ROOT / "data" / "yb_weth.json"
LLAMA = ROOT / "data" / "defillama_yb_weth.json"
FACTORY = "0x370a449FeBb9411c95bf897021377fe0B7D100c0"  # Yield Basis factory; markets(10) gives the addresses
MARKET = 10
LT = "0x2b9c9f3bdceb5d8e36a4704f08a78fca53343cea"      # yb-WETH share token
POOL = "0x656341ef90b622c6634e0573772ffb7f3669b9f3"    # Curve WETH/crvUSD pool behind it
STAKER = "0xd829456fd63ada7de0657714a3a7a26de403e3d8"  # Gauge: staked shares earn YB instead of fees
AMM = "0x5f8d24f33cc5a1d5d1bf012261e6a2214c92233c"     # Yield Basis AMM: borrows crvUSD against pool LP
START = "2026-09-20T00:00:00+00:00"  # First day DeFiLlama lists the pool
LLAMA_POOLS = {  # DeFiLlama pool IDs for market 10
    "unstaked": "944c101a-ea3b-5f0a-a2d3-e7580f99c69b",
    "staked": "d48e68fc-cfea-5091-9626-b527ef010255",
}
ADAPTER = "https://github.com/DefiLlama/yield-server/blob/master/src/adaptors/yield-basis/index.js"
WAD = 10**18
YEAR_DAYS = 365
HOURS_PER_YEAR = 8760
WEEK = 7 * 24  # Hours
SPIKE = 1.0    # An advertised APR at or above 100% counts as a spike
BURSTS = 6     # Best hours listed in the report
VOL_TRIGGER = 0.5  # Enter when ETH's trailing 24-hour volatility (annualized) reaches this...
VOL_CALM = 24      # ...after at least this many hours below it,
VOL_HOLD = 72      # and hold this many hours

FIELDS = (  # (name, contract, selector, argument)
    ("pps", LT, "99530b06", None),                 # pricePerShare(): WETH per yb-WETH share
    ("supply", LT, TOTAL_SUPPLY, None),
    ("staked", LT, BALANCE_OF, int(STAKER, 16)),
    ("eth", POOL, PRICE_ORACLE, None),             # crvUSD per WETH
    ("virtual_price", POOL, "bb7b8b80", None),     # get_virtual_price(): grows with fees only
    ("lp_price", POOL, "54f0f7d5", None),          # lp_price(): crvUSD per pool LP token
    ("lp_supply", POOL, TOTAL_SUPPLY, None),
    ("crvusd", POOL, BALANCES, 0),
    ("weth", POOL, BALANCES, 1),
    ("debt", AMM, "0b576c96", None),               # get_debt(): crvUSD the Yield Basis AMM owes
    ("collateral", AMM, "e0f038e7", None),         # collateral_amount(): pool LP tokens it holds
)


# --- Collection ---

def reading(block):
    out = batch(*(call(block, c, sel, *(() if arg is None else (arg,))) for _, c, sel, arg in FIELDS))
    return dict(block=block, **{name: str(uint(v)) for (name, *_), v in zip(FIELDS, out)})


def collect():
    blocks = list(range(block_at(START), latest() + 1, HOUR))
    rows = []
    for k in range(0, len(blocks), 20):
        chunk = blocks[k:k + 20]
        times = headers(chunk)
        rows += [dict(reading(b), utc=utc(times[b])) for b in chunk]
        print(rows[-1]["utc"][:16], flush=True)
    data = dict(market=MARKET, lt=LT, pool=POOL, staker=STAKER, amm=AMM, rows=rows)
    DATA.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def collect_llama():
    """DeFiLlama's daily TVL and APR for the staked and unstaked pools, with where they came from."""
    data = dict(retrieved=datetime.now(timezone.utc).date().isoformat(), adapter=ADAPTER,
                method="unstaked apyBase = (pricePerShare now / pricePerShare 7 days ago)^(365/7) - 1")
    for name, pool in LLAMA_POOLS.items():
        url = f"https://yields.llama.fi/chart/{pool}"
        code, body = get(url)
        if code != 200:
            raise RuntimeError(f"DeFiLlama returned {code} for {url}")
        rows = [dict(date=r["timestamp"][:10], tvl_usd=r.get("tvlUsd"), apy_base=r.get("apyBase"),
                     apy_reward=r.get("apyReward")) for r in json.loads(body)["data"]]
        data[name] = dict(url=url, page=f"https://defillama.com/yields/pool/{pool}", rows=rows)
    LLAMA.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def verify():
    for row in load()["rows"][::48]:
        if reading(row["block"]) != {k: v for k, v in row.items() if k != "utc"}:
            raise ValueError(f"yb-WETH reading differs at {row['block']}")
    print("yb-WETH readings match the archive", flush=True)


# --- Offline analysis ---

def load():
    return json.loads(DATA.read_text())


def load_llama():
    return json.loads(LLAMA.read_text())


def val(row, key):
    return int(row[key]) / WAD


def pps(row):
    return val(row, "pps")


def eth(row):
    return val(row, "eth")


def at(rows, block):
    """The last reading at or before a block."""
    return max((r for r in rows if r["block"] <= block), key=lambda r: r["block"])


def apr(rows, row, days=7):
    """DeFiLlama's method: share-value growth over the trailing window, compounded to a year."""
    return (pps(row) / pps(at(rows, row["block"] - days * DAY))) ** (YEAR_DAYS / days) - 1


def hold(rows, row, days):
    """Return in WETH, and in dollars, for a buyer who enters at row and holds for days."""
    later = [r for r in rows if r["block"] >= row["block"] + days * DAY]
    if not later:
        return None
    end = later[0]
    return dict(end=end, weth=pps(end) / pps(row) - 1, usd=pps(end) * eth(end) / (pps(row) * eth(row)) - 1)


def daily(rows):
    """The last reading of each complete UTC day, which is when DeFiLlama's figure for that day is taken."""
    last = {r["utc"][:10]: r for r in rows}
    return [r for r in last.values() if r["utc"][11:13] == "23"]


def leverage(row):
    """Pool LP value held by the Yield Basis AMM over its equity; about 2 by design."""
    assets = val(row, "collateral") * val(row, "lp_price")
    return assets / (assets - val(row, "debt"))


def legs(a, b):
    """Returns between two readings, each as a fraction.

    fee_pool:  plain Curve LP fees only (virtual price), no IL.
    fee_yb:    the same fees at the AMM's average leverage, before interest and rebalancing: the no-IL
               figure for a yb-WETH holder.
    lp_usd:    plain Curve LP, all-in, in dollars (crvUSD).
    hodl_usd:  holding the LP's starting crvUSD and WETH instead.
    il:        plain LP against holding, with fees taken out: the impermanent loss.
    vs_hodl:   plain LP against holding, fees and IL together.
    yb_weth:   yb-WETH in WETH, what DeFiLlama annualizes: fees, rebalancing losses, interest, admin fees.
    eth_usd:   ETH price.
    yb_usd:    yb-WETH in dollars.
    """
    fee_pool = val(b, "virtual_price") / val(a, "virtual_price") - 1
    lev = (leverage(a) + leverage(b)) / 2
    lp_usd = val(b, "lp_price") / val(a, "lp_price") - 1
    share = val(a, "crvusd") / (val(a, "crvusd") + val(a, "weth") * eth(a))
    eth_usd = eth(b) / eth(a) - 1
    hodl_usd = share + (1 - share) * (1 + eth_usd) - 1
    yb_weth = pps(b) / pps(a) - 1
    return dict(fee_pool=fee_pool, fee_yb=fee_pool * lev, lp_usd=lp_usd, hodl_usd=hodl_usd,
                il=(1 + lp_usd) / (1 + fee_pool) / (1 + hodl_usd) - 1,
                vs_hodl=(1 + lp_usd) / (1 + hodl_usd) - 1,
                yb_weth=yb_weth, eth_usd=eth_usd, yb_usd=(1 + yb_weth) * (1 + eth_usd) - 1, leverage=lev)


def yearly(r, days):
    """DeFiLlama's annualization, so every column compares with the advertised APR."""
    return (1 + r) ** (YEAR_DAYS / days) - 1 if r > -1 else -1.0


def span(a, b):
    return (b["block"] - a["block"]) / DAY


def weeks(rows):
    """Consecutive seven-day windows from the first reading."""
    out, a = [], rows[0]
    while True:
        later = [r for r in rows if r["block"] >= a["block"] + 7 * DAY]
        if not later:
            return out
        out.append((a, later[0]))
        a = later[0]


def bursts(rows, n=BURSTS):
    """The n hours with the largest gain in WETH per share, in time order."""
    pairs = sorted(zip(rows, rows[1:]), key=lambda p: pps(p[1]) / pps(p[0]), reverse=True)[:n]
    return sorted(pairs, key=lambda p: p[0]["block"])


def spikes(rows):
    """Days when the seven-day APR printed at least SPIKE, as a buyer would have seen it."""
    return [r for r in daily(rows) if r["block"] - 7 * DAY >= rows[0]["block"] and apr(rows, r) >= SPIKE]


def realized_vol(rows, i, hours=24):
    """Annualized ETH volatility over the hours before reading i, from hourly log returns."""
    moves = [math.log(eth(rows[k + 1]) / eth(rows[k])) for k in range(max(0, i - hours), i)]
    return math.sqrt(sum(x * x for x in moves) / len(moves) * HOURS_PER_YEAR) if moves else None


def ahead(rows, i, hours):
    """yb-WETH return in WETH over the next hours."""
    return pps(rows[i + hours]) / pps(rows[i]) - 1


def middle(rows):
    """Indexes with a full week of readings before and after."""
    return range(WEEK, len(rows) - WEEK)


def volatility_buckets(rows, hours=24):
    """Readings split into quarters by trailing ETH volatility, with the average yb-WETH return after each."""
    pts = sorted((realized_vol(rows, i, hours), ahead(rows, i, 24), ahead(rows, i, WEEK)) for i in middle(rows))
    size = len(pts) // 4
    out = []
    for k in range(4):
        part = pts[k * size:(k + 1) * size] if k < 3 else pts[3 * size:]
        out.append(dict(low=part[0][0], high=part[-1][0], count=len(part),
                        day=sum(p[1] for p in part) / len(part), week=sum(p[2] for p in part) / len(part)))
    return out


def median_vol(rows, hours=24):
    vols = sorted(realized_vol(rows, i, hours) for i in middle(rows))
    return vols[len(vols) // 2]


def vol_entries(rows, trigger=VOL_TRIGGER, calm=VOL_CALM, hold_hours=VOL_HOLD):
    """Entries when ETH's trailing volatility first reaches the trigger after a calm stretch, each held a fixed
    number of hours. A new entry waits for the previous hold to end."""
    vol = [realized_vol(rows, i) for i in range(len(rows))]
    starts = {rows.index(x) for x, _ in bursts(rows)}
    out, last = [], None
    for i in range(24 + calm, len(rows)):
        if last is not None and i <= last + hold_hours:
            continue
        if vol[i] >= trigger and all(v < trigger for v in vol[i - calm:i]):
            j = min(i + hold_hours, len(rows) - 1)
            caught = sorted(k for k in starts if i <= k < j)
            out.append(dict(entry=rows[i], exit=rows[j], hours=j - i, vol=vol[i],
                            weth=pps(rows[j]) / pps(rows[i]) - 1,
                            usd=pps(rows[j]) * eth(rows[j]) / (pps(rows[i]) * eth(rows[i])) - 1,
                            lead=caught[0] - i if caught else None))
            last = i
    return out


def vol_summary(rows, entries):
    """The entries compounded, the share of hours invested, and the APR while invested."""
    weth = usd = 1.0
    for e in entries:
        weth *= 1 + e["weth"]
        usd *= 1 + e["usd"]
    hours = sum(e["hours"] for e in entries)
    return dict(fired=len(entries), caught=sum(e["lead"] is not None for e in entries), weth=weth - 1,
                usd=usd - 1, invested=hours / (len(rows) - 1), apr=yearly(weth - 1, hours / 24))


def pct(x):
    return f"{x:+.1%}"


def report(data, llama):
    rows = data["rows"]
    shown = {r["date"]: r["apy_base"] for r in llama["unstaked"]["rows"]}
    first, last = rows[0], rows[-1]
    whole, days = legs(first, last), span(first, last)
    lines = [
        "# Yield Basis WETH pool: the advertised APR, with and without impermanent loss",
        "",
        f"Yield Basis market {data['market']} turns WETH into [yb-WETH](https://etherscan.io/address/{LT}). The "
        f"[Yield Basis AMM](https://etherscan.io/address/{AMM}) holds LP tokens of the "
        f"[Curve WETH/crvUSD pool](https://etherscan.io/address/{POOL}) and borrows crvUSD against them, about two "
        "times leveraged, so that the position moves one-for-one with ETH. That is how it claims to remove "
        "impermanent loss. Holders who do not stake keep the trading fees; holders who stake earn YB instead.",
        "",
        f"The APR comes from [DeFiLlama's yields API]({llama['unstaked']['page']}), not from Pharos: "
        f"the growth in WETH per yb-WETH share over seven days, compounded to a year ([adapter]({llama['adapter']})). "
        "Weeks when the share value fell are shown as zero.",
        "",
        f"Readings every {HOUR} blocks in [data/yb_weth.json](../data/yb_weth.json); DeFiLlama's daily series in "
        "[data/defillama_yb_weth.json](../data/defillama_yb_weth.json). Every annual figure below uses DeFiLlama's "
        "compounding so the columns compare.",
        "",
        "## What each figure includes",
        "",
        "| Figure | Includes | Leaves out |",
        "|:---|:---|:---|",
        "| Fee APR, plain Curve LP | Trading fees (Curve's virtual price) | Impermanent loss, price moves |",
        "| Fee APR, yb-WETH | The same fees at the AMM's leverage | "
        "Interest on the crvUSD debt, rebalancing losses, admin fees |",
        "| Plain LP against holding | Fees and impermanent loss, against keeping the LP's starting crvUSD and WETH | |",
        "| yb-WETH in WETH (the advertised APR) | Fees, rebalancing losses, interest, admin fees | The ETH price |",
        "| yb-WETH in dollars | Everything, including ETH's own fall | |",
        "",
        f"## Whole period: {first['utc'][:10]} to {last['utc'][:10]} ({days:.0f} days)",
        "",
        "| Figure | Period return | Annualized |",
        "|:---|---:|---:|",
        f"| Fee APR, plain Curve LP (no IL) | {pct(whole['fee_pool'])} | {pct(yearly(whole['fee_pool'], days))} |",
        f"| Fee APR, yb-WETH at {whole['leverage']:.2f}x (no IL, no interest) | {pct(whole['fee_yb'])} | "
        f"{pct(yearly(whole['fee_yb'], days))} |",
        f"| Impermanent loss of a plain LP | {pct(whole['il'])} | |",
        f"| Plain LP against holding, with IL | {pct(whole['vs_hodl'])} | {pct(yearly(whole['vs_hodl'], days))} |",
        f"| yb-WETH in WETH (advertised basis) | {pct(whole['yb_weth'])} | {pct(yearly(whole['yb_weth'], days))} |",
        f"| ETH price | {pct(whole['eth_usd'])} | |",
        f"| Plain LP in dollars | {pct(whole['lp_usd'])} | |",
        f"| yb-WETH in dollars | {pct(whole['yb_usd'])} | |",
        "",
        "## Week by week",
        "",
        "| Week from (UTC) | ETH | Fee APR, LP | Fee APR, yb-WETH | IL, LP | LP against holding | "
        "yb-WETH in WETH, APR | yb-WETH in dollars |",
        "|:---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for x, y in weeks(rows):
        g, d = legs(x, y), span(x, y)
        lines.append(f"| {x['utc'][:10]} | {pct(g['eth_usd'])} | {pct(yearly(g['fee_pool'], d))} | "
                     f"{pct(yearly(g['fee_yb'], d))} | {pct(g['il'])} | {pct(yearly(g['vs_hodl'], d))} | "
                     f"{pct(yearly(g['yb_weth'], d))} | {pct(g['yb_usd'])} |")
    lines += [
        "",
        "## The hours that made the APR",
        "",
        f"The {BURSTS} largest hourly gains in WETH per share, out of {len(rows) - 1:,} hours. Each one is a sharp "
        "ETH move. The yb-WETH gain is often more than twice the Curve fee figure; the rest comes from the Yield "
        "Basis AMM's own rebalancing trades, not from Curve's fees.",
        "",
        "| Hour from (UTC) | yb-WETH in WETH | Curve fees (virtual price) | ETH in the hour |",
        "|:---|---:|---:|---:|",
    ]
    total = 1.0
    for x, y in bursts(rows):
        g = legs(x, y)
        total *= 1 + g["yb_weth"]
        lines.append(f"| {x['utc'][:16]} | {pct(g['yb_weth'])} | {pct(g['fee_pool'])} | {pct(g['eth_usd'])} |")
    lines += [
        "",
        f"Together these {BURSTS} hours added {total - 1:+.1%}; the whole period added {pct(whole['yb_weth'])}.",
        "",
        "## Recent ETH volatility and what came next",
        "",
        "Observations, not a tested rule: two bursts in 77 days cannot establish one. Each hourly reading with a "
        "week of history before and after is placed by its trailing 24-hour ETH volatility (annualized), then "
        "the yb-WETH return in WETH that followed is averaged. Overlapping windows count the same burst many times.",
        "",
        "| Trailing ETH volatility | Readings | Next 24 hours | Next 7 days |",
        "|:---|---:|---:|---:|",
    ]
    for k, q in enumerate(volatility_buckets(rows), 1):
        lines.append(f"| Quarter {k}: {q['low']:.0%} to {q['high']:.0%} | {q['count']} | {q['day']:+.2%} | "
                     f"{q['week']:+.2%} |")
    lines += [
        "",
        f"Trailing volatility at the start of each of the {BURSTS} best hours, against a median of "
        f"{median_vol(rows):.0%}:",
        "",
        "| Hour from (UTC) | Trailing 24 hours | Trailing 72 hours |",
        "|:---|---:|---:|",
    ]
    for x, _ in bursts(rows):
        i = rows.index(x)
        lines.append(f"| {x['utc'][:16]} | {realized_vol(rows, i):.0%} | {realized_vol(rows, i, 72):.0%} |")
    entries = vol_entries(rows)
    total = vol_summary(rows, entries)
    always = whole["yb_weth"]
    lines += [
        "",
        "## Entering when volatility wakes up",
        "",
        f"Entry: the first hour ETH's trailing 24-hour volatility reaches {VOL_TRIGGER:.0%} after at least "
        f"{VOL_CALM} hours below it. Exit: {VOL_HOLD} hours later. Returns are in WETH, the advertised basis; "
        "a burst is caught when one of the best hours above starts inside the hold.",
        "",
        "| Entry (UTC) | Volatility at entry | Exit (UTC) | yb-WETH in WETH | yb-WETH in dollars | Burst caught |",
        "|:---|---:|:---|---:|---:|:---|",
    ]
    for e in entries:
        caught = f"yes, {e['lead']} hours later" if e["lead"] is not None else ""
        lines.append(f"| {e['entry']['utc'][:16]} | {e['vol']:.0%} | {e['exit']['utc'][:16]} | {pct(e['weth'])} | "
                     f"{pct(e['usd'])} | {caught} |")
    lines += [
        "",
        f"Together: {pct(total['weth'])} in WETH, invested {total['invested']:.0%} of the time, "
        f"{pct(total['apr'])} a year while invested. Held throughout: {pct(always)}, "
        f"{pct(yearly(always, days))} a year. In dollars the entries returned {pct(total['usd'])}.",
        "",
        "The trigger and hold were picked with these two bursts in view. Nearby settings follow; at 80% and "
        "above, the October entry comes after the first burst hour, so those rows have no warning for it.",
        "",
        "| Trigger | Hold | Entries | Bursts caught | yb-WETH in WETH | Time invested | APR while invested |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for trigger in (0.4, 0.5, 0.6, 0.8, 1.0):
        for hold_hours in (72, WEEK):
            t = vol_summary(rows, vol_entries(rows, trigger, VOL_CALM, hold_hours))
            lines.append(f"| {trigger:.0%} | {hold_hours // 24} days | {t['fired']} | {t['caught']} | "
                         f"{pct(t['weth'])} | {t['invested']:.0%} | {pct(t['apr'])} |")
    lines += [
        "",
        f"## Buying when the APR printed {SPIKE:.0%} or more",
        "",
        "The advertised figure looks back a week. A buyer who saw it could only earn what came next. "
        "DeFiLlama's date is the day its reading ends; the chain figure is the last hourly reading of that day.",
        "",
        "| Day (UTC) | DeFiLlama APR | Rebuilt from the chain | Next 7 days in WETH | as APR | "
        "Next 7 days in dollars | Next 30 days in WETH | as APR | Next 30 days in dollars |",
        "|:---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in spikes(rows):
        cells = []
        for n in (7, 30):
            h = hold(rows, r, n)
            cells += [pct(h["weth"]), pct(yearly(h["weth"], n)), pct(h["usd"])] if h else ["n/a"] * 3
        published = shown.get(r["utc"][:10])
        lines.append(f"| {r['utc'][:10]} | {'n/a' if published is None else f'{published:.0f}%'} | "
                     f"{apr(rows, r):+.0%} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--collect", action="store_true", help="Collect hourly archive readings")
    parser.add_argument("--collect-llama", action="store_true", help="Read DeFiLlama's daily APR series")
    parser.add_argument("--verify", action="store_true", help="Recheck every 48th reading against the archive")
    parser.add_argument("--report", action="store_true", help="Print the tables")
    args = parser.parse_args()
    if args.collect:
        collect()
    elif args.collect_llama:
        collect_llama()
    elif args.verify:
        verify()
    elif args.report:
        print(report(load(), load_llama()), end="")
    else:
        parser.print_help()
