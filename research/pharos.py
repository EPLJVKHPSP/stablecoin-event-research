"""What pharos.watch published about stUSDS and crvUSD, saved with its source and read time, and set
against the chain.

    python3 -m research.pharos --collect   # read Pharos's free data again
    python3 -m research.pharos --verify    # recheck the dated daily files, which should never change

Pharos publishes dated daily score files and a rolling depeg export for free. Profile and case-study
pages change over time, so their extracts are snapshots: the text is kept verbatim with the time it
was read. No keyed endpoint is used.
"""
import argparse
import csv
import html
import io
import json
import re
from datetime import date, datetime, timedelta, timezone

from . import crvusd
from .chain import EXIT, LATE, NEXT_DAY, ROOT, get
from .model import capacity

DATA = ROOT / "data" / "pharos.json"
SITE = "https://pharos.watch"
COINS = ("stusds-sky", "crvusd-curve", "scrvusd-curve")
FIRST_DAY = date(2026, 9, 1)  # Probe dated files from here; earlier dates return 404
PAGES = {
    "stusds": dict(url=f"{SITE}/stablecoin/stusds-sky/", patterns=[
        r"Loan repayment restores some stUSDS withdrawal capacity",
        r"On November 30, .*",
        r"stUSDS depositors supply USDS .*",
        r"Auction shortfall is socialized.*",
    ]),
    "crvusd": dict(url=f"{SITE}/stablecoin/crvusd-curve/", patterns=[
        r"At block 26,521,651 the five PegKeeper pairs held.*",
        r"Only PegKeeper contracts redeem; holders exit through markets\.",
        r"Peg Stability Reserve \(PegKeeper\) contracts deposit or withdraw.*",
    ]),
    "crvusd_case_study": dict(url=f"{SITE}/learn/case-studies/crvusd-exploit-trilogy/", patterns=[
        r"Three exploit-driven stress events .*",
        r"A freshly deployed Resupply market .*\$0\.968.*",
        r"PegKeeper inventory and reach:.*",
        r"Founder and whale loan concentration:.*",
        r"Downstream dependencies:.*",
    ]),
}


# --- Collection ---

def text_lines(page):
    page = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    page = html.unescape(re.sub(r"<[^>]+>", "\n", page))
    return [line.strip() for line in page.split("\n") if line.strip()]


def daily(day):
    """The tracked coins in one dated score file, or None when Pharos did not publish one that day."""
    url = f"{SITE}/datasets/scores-latest/{day}.json"
    code, body = get(url)
    if code != 200:
        return None
    data = json.loads(body)
    fields = ("safetyScore", "safetyGrade", "dewsScore", "dewsBand", "liquidityScore")
    rows = {r["stablecoinId"]: {k: r.get(k) for k in fields} for r in data["rows"] if r["stablecoinId"] in COINS}
    meta = data["_meta"]
    return dict(date=day, url=url, as_of=meta.get("asOfISO"), methodology=meta.get("methodologyLabel"), coins=rows)


def depeg_export():
    url = f"{SITE}/datasets/depeg-history/latest.csv"
    _, body = get(url)
    lines = body.splitlines()
    header = next((line for line in lines if line.startswith("#")), "")
    rows = list(csv.DictReader(io.StringIO("\n".join(line for line in lines if not line.startswith("#")))))
    return dict(url=url, header=header, events=len(rows),
                first=min(r["startedAtISO"] for r in rows), last=max(r["startedAtISO"] for r in rows),
                coins={c: [r for r in rows if r["stablecoinId"] == c] for c in COINS})


def page(spec):
    code, body = get(spec["url"])
    lines = text_lines(body)
    found = {p: next((line for line in lines if re.fullmatch(p, line)), None) for p in spec["patterns"]}
    return dict(url=spec["url"], status=code, excerpts=[v for v in found.values() if v],
                missing=[k for k, v in found.items() if not v])


def collect():
    now = datetime.now(timezone.utc)
    days, day = [], FIRST_DAY
    while day <= now.date():
        found = daily(day.isoformat())
        if found:
            days.append(found)
            print(day, flush=True)
        day += timedelta(days=1)
    data = dict(retrieved=now.isoformat(timespec="seconds"), daily=days, depeg_export=depeg_export(),
                pages={k: page(v) for k, v in PAGES.items()})
    DATA.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def verify():
    data = load()
    for row in data["daily"]:
        if daily(row["date"]) != row:
            raise ValueError(f"Pharos daily file differs for {row['date']}")
    print(f"{len(data['daily'])} dated Pharos files match", flush=True)


# --- Offline analysis ---

def load():
    return json.loads(DATA.read_text())


def gap(data, start, end):
    """Dated files published between two dates, inclusive."""
    return [d["date"] for d in data["daily"] if start <= d["date"] <= end]


def excerpt(data, page_key, needle):
    return next((e for e in data["pages"][page_key]["excerpts"] if needle in e), None)


def lowest(check):
    """Lowest 10,000 crvUSD sale price in each traded pool during a spot check."""
    return crvusd.spot_low(check, "usdc")[0], crvusd.spot_low(check, "usdt")[0]


def report(data, rows, crv):
    """Pharos's daily scores and notes, then each claim set against the chain."""
    days = [d["date"] for d in data["daily"]]
    gaps = [(x, y) for x, y in zip(days, days[1:]) if (date.fromisoformat(y) - date.fromisoformat(x)).days > 7]
    lines = [
        "# What Pharos showed, next to the chain",
        "",
        f"Pharos data in [data/pharos.json](../data/pharos.json), read {data['retrieved'][:16]} UTC. Dated daily "
        "files never change; page extracts are verbatim snapshots and can differ from the live pages. "
        f"Dated files exist for {len(days)} days from {days[0]} to {days[-1]}"
        + "".join(f"; none between {x} and {y}" for x, y in gaps) + ".",
        "",
        "## Daily scores",
        "",
        "Safety score and grade, DEWS stress score and band (Pharos's depeg early-warning system), and "
        "liquidity score. DEWS does not cover NAV tokens such as stUSDS.",
        "",
        "| Date | stUSDS safety | stUSDS liquidity | crvUSD safety | crvUSD DEWS | crvUSD liquidity | Method |",
        "|:---|---:|---:|---:|---:|---:|:---|",
    ]
    for d in data["daily"]:
        st, cv = d["coins"].get("stusds-sky", {}), d["coins"].get("crvusd-curve", {})
        dews = f"{cv['dewsScore']} {cv['dewsBand']}" if cv.get("dewsBand") else "none"
        lines.append(f"| {d['date']} | {st.get('safetyScore')} {st.get('safetyGrade')} | {st.get('liquidityScore')} | "
                     f"{cv.get('safetyScore')} {cv.get('safetyGrade')} | {dews} | {cv.get('liquidityScore')} | "
                     f"{(d['methodology'] or '').split(' | ')[0]} |")
    lines += ["", "## Notes and watchpoints, verbatim", ""]
    for key, title in (("stusds", "stUSDS profile"), ("crvusd", "crvUSD profile"),
                       ("crvusd_case_study", "crvUSD case study")):
        page_data = data["pages"][key]
        lines += [f"**[{title}]({page_data['url']})**", ""]
        lines += [f"> {e}" for e in page_data["excerpts"]]
        lines.append("")
    export = data["depeg_export"]
    spots = {c["name"]: c for c in crv["spot_checks"]}
    resupply = lowest(spots["2025-06-26 Resupply exploit"])
    cmc = lowest(spots["2025-12-05 CoinMarketCap all-time low"])
    dip, dip_at = crvusd.spot_low(spots["2026-10-29 USDC-pool dip"], "usdc")
    now = crv["now"]
    usdc_pool, usdt_pool = (int(now["signals"]["pools"][n][0]) / crvusd.MICRO for n in ("USDC", "USDT"))
    spare = [capacity(rows[b]) / 10**6 for b in (EXIT, LATE, NEXT_DAY)]
    lines += [
        "## Cross-checks",
        "",
        "| Claim | Source | Chain | Verdict |",
        "|:---|:---|:---|:---|",
        f"| Resupply exploit pushed crvUSD to about $0.968 (June 2025) | Pharos case study | Lowest 10,000 crvUSD "
        f"sale every five minutes, 25–27 June: {resupply[0]:.4f} (USDC pool), {resupply[1]:.4f} (USDT pool) | "
        "Not seen in the main PegKeeper pools; the low was elsewhere |",
        f"| All-time low $0.9547 on 5 Dec 2025 | CoinMarketCap | Lowest every five minutes, 4–6 Dec: {cmc[0]:.4f} "
        f"(USDC), {cmc[1]:.4f} (USDT) | Not tradeable at size in the main pools |",
        f"| No crvUSD or stUSDS depeg events between {export['first'][:10]} and {export['last'][:10]} | Pharos depeg "
        f"export ({export['events']} events) | crvUSD/USDC pool at {dip:.4f} at {dip_at[11:16]} UTC on "
        "29 Oct 2026, while the USDT pool stayed near peg | Agrees for crvUSD as a whole; the dip was one pool |",
        "| stUSDS: $17.4 million available for withdrawals on 30 Nov | Pharos note citing Sky's dashboard | "
        f"Vault spare cash {spare[0]:,.1f}M at 20:09, {spare[1]:,.1f}M at 22:11, {spare[2]:,.1f}M at 11:59 on "
        "1 Dec | Consistent with a reading later on 30 Nov; the note gives no time |",
        "| PegKeeper pairs held 1.19M USDC and 1.59M USDT at block 26,521,651 (29 Nov) | Pharos crvUSD profile | "
        f"On {now['utc'][:10]}: {usdc_pool / 10**6:,.2f}M USDC and {usdt_pool / 10**6:,.2f}M USDT in the same "
        "pools | Same order of size: thin stablecoin depth behind crvUSD |",
        "| stUSDS grade 69 (B-) on 7 Nov, 63 (C+) on 5 Dec, no DEWS | Pharos daily files | Vault spare cash "
        "was under 1 USDS at every snapshot from 18 Nov until repayment on 30 Nov | Grades did not flag the "
        "freeze; no file was published during it |",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--collect", action="store_true", help="Read Pharos's free data again")
    parser.add_argument("--verify", action="store_true", help="Recheck the dated daily files")
    args = parser.parse_args()
    if args.collect:
        collect()
    elif args.verify:
        verify()
    else:
        parser.print_help()
