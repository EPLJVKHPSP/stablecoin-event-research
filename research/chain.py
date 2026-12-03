"""Read-only Ethereum archive queries for the stUSDS case. Python 3.10+ and curl."""
import argparse
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from time import sleep

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "snapshots.json"
POOL = "0x2C7C98A3b1582D83c43987202aEFf638312478aE"
AAVE = "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2"
USDS = "0xdc035d45d973e3ec169d2276ddab16f1e407384f"
UNIT = 10**18
RPC = os.getenv("ETH_RPC_URL", "https://eth-mainnet.public.blastapi.io")


def batch(*queries):
    """Match by request ID because RPC servers can reorder batch responses."""
    payload = [dict(jsonrpc="2.0", id=i, method=m, params=p)
               for i, (m, p) in enumerate(queries, 1)]
    for attempt in range(3):
        try:
            raw = subprocess.run(
                ["curl", "-fsS", "--max-time", "25", "-H", "Content-Type: application/json",
                 "--data-binary", "@-", RPC], input=json.dumps(payload), text=True,
                capture_output=True,
            )
            if raw.returncode:
                raise RuntimeError(f"curl failed with exit status {raw.returncode}")
            response = json.loads(raw.stdout)
            if not isinstance(response, list):
                raise RuntimeError("Expected an RPC batch response")
            rows = {item["id"]: item for item in response}
            for row in rows.values():
                if "error" in row:
                    raise RuntimeError(row["error"]["message"])
            return [rows[i]["result"] for i in range(1, len(payload) + 1)]
        except (RuntimeError, ValueError, KeyError):
            if attempt == 2:
                raise
            sleep(2 ** attempt)


def call(block, target, selector, *args):
    data = "0x" + selector + "".join(f"{n:064x}" for n in args)
    return "eth_call", [{"to": target, "data": data}, hex(block)]


def quote(block, i, j, amount):
    # Curve get_dy(int128,int128,uint256)
    return call(block, POOL, "5e0d443f", i, j, amount)


def uint(value):
    if len(value) != 66 or not value.startswith("0x"):
        raise ValueError("Expected a single ABI word")
    return int(value, 16)


VAULT = "0x99cd4ec3f88a45940936f469e4bb72a2a701eeb9"
TARGET = 50000  # stUSDS shares
SIZES = (10000, 25000, 50000, 100000, 250000, 500000)
BLOCKS = (26441798, 26478290, 26522569, 26528685, 26528700, 26528725,
          26528750, 26528775, 26528850, 26529148, 26529713, 26529715,
          26530371, 26530394, 26531000, 26535122)
ENTRY = 26528700
EXIT = 26530394


def header(block):
    # Use an individual request for block headers with large transaction lists.
    body = dict(jsonrpc="2.0", id=1, method="eth_getBlockByNumber", params=[hex(block), False])
    for attempt in range(3):
        try:
            result = subprocess.run(
                ["curl", "-fsS", "--max-time", "25", "-H", "Content-Type: application/json",
                 "--data-binary", "@-", RPC], input=json.dumps(body), text=True,
                capture_output=True,
            )
            h = json.loads(result.stdout)["result"]
            if int(h["number"], 16) != block:
                raise ValueError("Incorrect block number")
            return h["hash"], datetime.fromtimestamp(int(h["timestamp"], 16), timezone.utc).isoformat()
        except (ValueError, KeyError, TypeError):
            if attempt == 2:
                raise RuntimeError(f"Missing header at {block}") from None
            sleep(2 ** attempt)


def snapshot(block):
    block_hash, timestamp = header(block)
    # convertToAssets(1e18), maxWithdraw(pool), getReserveNormalizedVariableDebt(USDS)
    nav, available, index = map(uint, batch(
        call(block, VAULT, "07a2d13a", UNIT),
        call(block, VAULT, "ce96cb77", int(POOL, 16)),
        call(block, AAVE, "386497fd", int(USDS, 16)),
    ))
    shares = {}
    for i in range(0, len(SIZES), 3):
        sizes = SIZES[i:i+3]
        outputs = batch(*(quote(block, 0, 1, size * UNIT) for size in sizes))
        shares.update({str(s): str(uint(v)) for s, v in zip(sizes, outputs, strict=True)})
    return dict(block=block, hash=block_hash, utc=timestamp, nav=str(nav),
                max_withdraw=str(available), debt_index=str(index), shares=shares)


def resale(entry):
    proceeds = {}
    for i in range(0, len(SIZES), 3):
        sizes = SIZES[i:i+3]
        outputs = batch(*(quote(EXIT, 1, 0, int(entry["shares"][str(s)])) for s in sizes))
        proceeds.update({str(s): str(uint(v)) for s, v in zip(sizes, outputs, strict=True)})
    return proceeds


def verify_target(block, cents):
    # A monotone quote brackets the minimum spend at 0.01 USDS resolution.
    cent = UNIT // 100
    upper, lower = map(uint, batch(quote(block, 0, 1, cents * cent),
                                   quote(block, 0, 1, (cents - 1) * cent)))
    if not lower < TARGET * UNIT <= upper:
        raise ValueError(f"Invalid stUSDS target bracket at {block}")
    result = dict(cost_cents=cents, shares=str(upper), shares_at_cent_less=str(lower))
    if block == EXIT:
        result["sale"] = str(uint(batch(quote(block, 1, 0, TARGET * UNIT))[0]))
    return result


def verify(blocks):
    records = {r["block"]: r for r in json.loads(DATA.read_text())}
    for block in blocks:
        current = snapshot(block)
        if block == ENTRY:
            current["resale_at_exit"] = resale(current)
        expected = records[block]
        current["target"] = verify_target(block, expected["target"]["cost_cents"])
        if current != expected:
            diff = [k for k in current.keys() | expected.keys() if current.get(k) != expected.get(k)]
            raise ValueError(f"Archive mismatch at {block} in {diff}")
        print(f"{block} matches the archive", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="Verify every sampled block")
    args = parser.parse_args()
    verify(BLOCKS if args.all else (ENTRY, EXIT))
