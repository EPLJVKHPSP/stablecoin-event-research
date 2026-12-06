"""Read-only Ethereum archive access, and the stUSDS collector built on it.

Shared helpers (JSON-RPC batches, contract calls, block times) are used by every example.
The stUSDS commands:

    python3 -m research.chain                  # verify the entry and exit snapshots
    python3 -m research.chain --all            # verify all 16 snapshots
    python3 -m research.chain --sizes          # rerun the size search and compare
    python3 -m research.chain --hourly         # collect the hourly timing scan
    python3 -m research.chain --verify-hourly  # recheck every 24th hourly reading

Set ETH_RPC_URL to use another archive provider. Needs Python 3.10+ and curl.
"""
import argparse
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from time import sleep

from .sizing import search

ROOT = Path(__file__).resolve().parents[1]
RPC = os.getenv("ETH_RPC_URL", "https://eth-mainnet.public.blastapi.io")
ATTEMPTS = 7
HOUR = 300  # Blocks, at 12 seconds each
DAY = 24 * HOUR

# Function selectors: the first four bytes of keccak256 of each signature.
GET_DY = "5e0d443f"              # Curve get_dy(int128,int128,uint256)
BALANCES = "4903b0d1"            # Curve balances(uint256)
COINS = "c6610657"               # Curve coins(uint256)
PRICE_ORACLE = "86fc88d3"        # price_oracle()
TOTAL_SUPPLY = "18160ddd"        # totalSupply()
BALANCE_OF = "70a08231"          # balanceOf(address)
DECIMALS = "313ce567"            # decimals()
CONVERT_TO_ASSETS = "07a2d13a"   # ERC-4626 convertToAssets(uint256)
MAX_WITHDRAW = "ce96cb77"        # ERC-4626 maxWithdraw(address)
DEBT_INDEX = "386497fd"          # Aave getReserveNormalizedVariableDebt(address)
ILKS = "d9638d36"                # Vat and Jug ilks(bytes32)
DUE = "08bf162f"                 # Clipper Due()

# stUSDS
DATA = ROOT / "data" / "snapshots.json"
HOURLY = ROOT / "data" / "stusds_hourly.json"
POOL = "0x2C7C98A3b1582D83c43987202aEFf638312478aE"   # Curve USDS/stUSDS
VAULT = "0x99cd4ec3f88a45940936f469e4bb72a2a701eeb9"  # stUSDS
AAVE = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2"   # Aave V3 Ethereum Core pool
USDS = "0xdc035d45d973e3ec169d2276ddab16f1e407384f"
# Immutables of the stUSDS vault: vat(), jug(), clip() and ilk() ("LSEV2-SKY-A").
VAT = "0x35d1b3f3d7966a1dfe207aa4514c12a259a0492b"
JUG = "0x19c0976f590d67707e62397c87829d896dc0f1f1"
CLIP = "0x836f56750517b1528b5078cba4ac4b94fbe4a399"
ILK = int.from_bytes(b"LSEV2-SKY-A".ljust(32, b"\0"), "big")
UNIT = 10**18
RAY = 10**27

TARGET = 50000  # stUSDS shares in the original fixed example
SIZES = (10000, 25000, 50000, 100000, 250000, 500000)  # Fixed USDS budgets
HOURLY_SIZES = (300_000, 500_000, 1_000_000)  # USDS budgets for the timing scan
BLOCKS = (26441798, 26478290, 26522569, 26528685, 26528700, 26528725,
          26528750, 26528775, 26528850, 26529148, 26529713, 26529715,
          26530371, 26530394, 26531000, 26535122)
ENTRY = 26528700
REPAID = 26529715  # First sample after the first large repayment in block 26,529,714
EXIT = 26530394
LATE = 26531000    # About two hours after the exit
NEXT_DAY = 26535122
STEP = 1000        # USDS either side of the best budget, to show it is a peak
UPPER = 20_000_000  # Search ceiling in USDS, far beyond the pool's depth


# --- JSON-RPC ---

def throttled(message):
    return any(w in message.lower() for w in ("capacity", "rate limit", "too many", "exceeded"))


def post(payload):
    raw = subprocess.run(
        ["curl", "-fsS", "--max-time", "25", "-H", "Content-Type: application/json",
         "--data-binary", "@-", RPC], input=json.dumps(payload), text=True, capture_output=True,
    )
    if raw.returncode:
        raise RuntimeError(f"curl failed with exit status {raw.returncode}")
    return json.loads(raw.stdout)


def batch(*queries, reverts=False):
    """Send (method, params) queries in one request and return their results in order.

    Responses are matched by ID because servers can reorder them. With reverts=True a call that
    reverts returns None instead of raising. Throttling is retried with backoff.
    """
    payload = [dict(jsonrpc="2.0", id=i, method=m, params=p) for i, (m, p) in enumerate(queries, 1)]
    for attempt in range(ATTEMPTS):
        try:
            response = post(payload)
            if not isinstance(response, list):
                raise RuntimeError("Expected an RPC batch response")
            rows = {item["id"]: item for item in response}
            for row in rows.values():
                if "error" in row and (not reverts or throttled(row["error"]["message"])):
                    raise RuntimeError(row["error"]["message"])
            return [rows[i].get("result") for i in range(1, len(payload) + 1)]
        except (RuntimeError, ValueError, KeyError):
            if attempt == ATTEMPTS - 1:
                raise
            sleep(min(2 ** attempt, 30))  # Public endpoints throttle bursts


def call(block, target, selector, *args):
    """An eth_call query with whole-word integer arguments."""
    data = "0x" + selector + "".join(f"{n:064x}" for n in args)
    return "eth_call", [{"to": target, "data": data}, hex(block)]


def uint(value):
    if len(value) != 66 or not value.startswith("0x"):
        raise ValueError("Expected a single ABI word")
    return int(value, 16)


def words(value, count):
    if len(value) != 2 + 64 * count or not value.startswith("0x"):
        raise ValueError(f"Expected {count} ABI words")
    return [int(value[2 + 64 * i:66 + 64 * i], 16) for i in range(count)]


def address(value):
    return "0x" + value[-40:]


def latest():
    """A recent block, a few minutes behind the head so every provider has it."""
    return int(batch(("eth_blockNumber", []))[0], 16) - 64


def headers(blocks):
    """Timestamps for blocks, in batches of 20."""
    out = {}
    for k in range(0, len(blocks), 20):
        chunk = blocks[k:k + 20]
        found = batch(*(("eth_getBlockByNumber", [hex(b), False]) for b in chunk))
        out.update({b: int(h["timestamp"], 16) for b, h in zip(chunk, found, strict=True)})
    return out


def block_at(when):
    """First block at or after an ISO time."""
    target = int(datetime.fromisoformat(when).timestamp())
    lo, hi = 1, latest()
    while lo < hi:
        mid = (lo + hi) // 2
        if headers([mid])[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def utc(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat()


def header(block):
    """Hash and time of one block, requested alone because some blocks carry large transaction lists."""
    body = dict(jsonrpc="2.0", id=1, method="eth_getBlockByNumber", params=[hex(block), False])
    for attempt in range(3):
        try:
            h = post(body)["result"]
            if int(h["number"], 16) != block:
                raise ValueError("Incorrect block number")
            return h["hash"], utc(int(h["timestamp"], 16))
        except (RuntimeError, ValueError, KeyError, TypeError):
            if attempt == 2:
                raise RuntimeError(f"Missing header at {block}") from None
            sleep(2 ** attempt)


def get(url):
    """Plain HTTPS GET, returning (status, body)."""
    out = subprocess.run(["curl", "-sS", "-L", "--max-time", "40", "-A", "Mozilla/5.0 (research script)",
                          "-w", "\n%{http_code}", url], capture_output=True, text=True)
    body, _, code = out.stdout.rpartition("\n")
    return int(code or 0), body


# --- stUSDS ---

def quote(block, i, j, amount):
    """Curve USDS/stUSDS quote: coin 0 is USDS, coin 1 is stUSDS."""
    return call(block, POOL, GET_DY, i, j, amount)


def vault_state(block):
    """Inputs to the vault's maxWithdraw limit, which caps every holder alike."""
    supply, chi, pool, vat_ilk, jug_ilk, due = batch(
        call(block, VAULT, TOTAL_SUPPLY),
        call(block, VAULT, CONVERT_TO_ASSETS, RAY),  # chi
        call(block, VAULT, BALANCE_OF, int(POOL, 16)),
        call(block, VAT, ILKS, ILK),
        call(block, JUG, ILKS, ILK),
        call(block, CLIP, DUE),
    )
    art, rate = words(vat_ilk, 5)[:2]
    duty, rho = words(jug_ilk, 2)
    return dict(total_supply=str(uint(supply)), chi=str(uint(chi)), pool_shares=str(uint(pool)),
                art=str(art), rate=str(rate), duty=str(duty), rho=str(rho), due=str(uint(due)))


def snapshot(block):
    block_hash, timestamp = header(block)
    nav, available, index = map(uint, batch(
        call(block, VAULT, CONVERT_TO_ASSETS, UNIT),
        call(block, VAULT, MAX_WITHDRAW, int(POOL, 16)),
        call(block, AAVE, DEBT_INDEX, int(USDS, 16)),
    ))
    shares = {}
    for i in range(0, len(SIZES), 3):
        sizes = SIZES[i:i + 3]
        outputs = batch(*(quote(block, 0, 1, size * UNIT) for size in sizes))
        shares.update({str(s): str(uint(v)) for s, v in zip(sizes, outputs, strict=True)})
    return dict(block=block, hash=block_hash, utc=timestamp, nav=str(nav),
                max_withdraw=str(available), debt_index=str(index), vault=vault_state(block),
                shares=shares)


def resale(entry):
    proceeds = {}
    for i in range(0, len(SIZES), 3):
        sizes = SIZES[i:i + 3]
        outputs = batch(*(quote(EXIT, 1, 0, int(entry["shares"][str(s)])) for s in sizes))
        proceeds.update({str(s): str(uint(v)) for s, v in zip(sizes, outputs, strict=True)})
    return proceeds


def verify_target(block, cents):
    """A monotone quote brackets the minimum spend for TARGET shares at 0.01 USDS resolution."""
    cent = UNIT // 100
    upper, lower = map(uint, batch(quote(block, 0, 1, cents * cent),
                                   quote(block, 0, 1, (cents - 1) * cent)))
    if not lower < TARGET * UNIT <= upper:
        raise ValueError(f"Invalid stUSDS target bracket at {block}")
    result = dict(cost_cents=cents, shares=str(upper), shares_at_cent_less=str(lower))
    if block == EXIT:
        result["sale"] = str(uint(batch(quote(block, 1, 0, TARGET * UNIT))[0]))
    return result


def exit_terms(rows):
    """Exit NAV, exit Aave index and vault spare cash at the common exit."""
    from .model import capacity_wei  # model imports this module, so import late
    end = rows[EXIT]
    return int(end["nav"]), int(end["debt_index"]), capacity_wei(end)


def size_pnl(shares, budget, entry, terms):
    """Exact vault-exit P&L in 1e-36 USDS units, so the search never rounds a sign."""
    nav1, index1, spare = terms
    if shares * nav1 // UNIT > spare:
        return -10**60
    return shares * nav1 * int(entry["debt_index"]) - budget * UNIT * UNIT * index1


def sizes(rows):
    """Best and break-even USDS budgets for every entry before the exit."""
    entries = [r for b, r in rows.items() if b < EXIT]
    terms = exit_terms(rows)
    cache = {}

    def shares(points):
        need = [p for p in points if p not in cache]
        for k in range(0, len(need), 20):
            chunk = need[k:k + 20]
            out = batch(*(quote(entries[i]["block"], 0, 1, b * UNIT) for i, b in chunk))
            cache.update({p: uint(v) for p, v in zip(chunk, out, strict=True)})
        return [cache[p] for p in points]

    def evaluate(points):
        return [size_pnl(s, b, entries[i], terms) for (i, b), s in zip(points, shares(points))]

    result = {}
    for i, (best, edge) in enumerate(search(len(entries), evaluate, UPPER)):
        below = max(1, best - STEP)
        probe = [(i, below), (i, best), (i, best + STEP)] + ([(i, edge), (i, edge + 1)] if edge is not None else [])
        q = dict(zip(probe, shares(probe)))
        item = dict(best=dict(budget=best, shares=str(q[(i, best)]),
                              shares_minus=str(q[(i, below)]), shares_plus=str(q[(i, best + STEP)])))
        if edge is not None:
            item["breakeven"] = dict(budget=edge, shares=str(q[(i, edge)]), shares_next=str(q[(i, edge + 1)]))
        result[entries[i]["block"]] = item
    return result


def hourly_row(block):
    """Curve quotes at fixed budgets, NAV and the Aave USDS index at one block."""
    values = [uint(v) for v in batch(*([quote(block, 0, 1, s * UNIT) for s in HOURLY_SIZES] +
                                       [call(block, VAULT, CONVERT_TO_ASSETS, UNIT),
                                        call(block, AAVE, DEBT_INDEX, int(USDS, 16))]))]
    return dict(block=block, nav=str(values[-2]), debt_index=str(values[-1]),
                shares={str(s): str(v) for s, v in zip(HOURLY_SIZES, values)})


def hourly():
    """Every hour from the first snapshot to the common exit, for the best entry time in hindsight."""
    blocks = list(range(BLOCKS[0], EXIT, HOUR))
    times = headers(blocks)
    rows = [dict(hourly_row(b), utc=utc(times[b])) for b in blocks]
    HOURLY.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")


def verify(blocks):
    records = {r["block"]: r for r in json.loads(DATA.read_text())}
    for block in blocks:
        current = snapshot(block)
        if block == ENTRY:
            current["resale_at_exit"] = resale(current)
        expected = records[block]
        current["target"] = verify_target(block, expected["target"]["cost_cents"])
        if "sizing" in expected:  # Checked separately by --sizes, which reruns the search
            current["sizing"] = expected["sizing"]
        if current != expected:
            diff = [k for k in current.keys() | expected.keys() if current.get(k) != expected.get(k)]
            raise ValueError(f"Archive mismatch at {block} in {diff}")
        print(f"{block} matches the archive", flush=True)


def verify_hourly():
    for row in json.loads(HOURLY.read_text())[::24]:
        if hourly_row(row["block"]) != {k: v for k, v in row.items() if k != "utc"}:
            raise ValueError(f"Hourly mismatch at {row['block']}")
        print(f"{row['block']} matches the archive", flush=True)


def verify_sizes():
    from .model import load
    rows = load()
    for block, found in sizes(rows).items():
        if found != rows[block].get("sizing"):
            raise ValueError(f"Size search differs from the archive at {block}")
        print(f"{block} sizes match the archive", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--all", action="store_true", help="Verify every sampled block")
    parser.add_argument("--sizes", action="store_true", help="Rerun the size search and compare it with the data")
    parser.add_argument("--hourly", action="store_true", help="Collect the hourly timing scan")
    parser.add_argument("--verify-hourly", action="store_true", help="Recheck every 24th hourly reading")
    args = parser.parse_args()
    if args.hourly:
        hourly()
    elif args.verify_hourly:
        verify_hourly()
    elif args.sizes:
        verify_sizes()
    else:
        verify(BLOCKS if args.all else (ENTRY, EXIT))
