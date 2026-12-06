"""Rebuild every page in docs/, or run one custom stUSDS replay from the command line.

    python3 -m research.report --build     # all pages (charts: python -m research.charts)
    python3 -m research.report             # 500,000 USDS one minute after the announcement
    python3 -m research.report --help      # every option
"""
import argparse
from decimal import Decimal as D

from . import crvusd, pharos, yb
from .chain import ENTRY, EXIT, HOURLY_SIZES, REPAID, ROOT, SIZES, UNIT
from .model import (POST, attribution, best_hour, capacity, discount, hurdle, load, load_hourly,
                    profitable, replay)

HEADLINE = 500_000  # USDS budget used in the README example


def timings(rows):
    return [r for b, r in rows.items() if ENTRY <= b <= REPAID]


def best_rows(rows):
    return [r for b, r in rows.items() if b < EXIT]


def report(rows, hourly):
    entry, end = rows[ENTRY], rows[EXIT]
    lines = [
        f"# stUSDS: buying {HEADLINE:,} USDS of shares",
        "",
        f"Each row is an alternative entry in one episode: {HEADLINE:,} USDS borrowed on Aave buys stUSDS on "
        "Curve, and the shares are redeemed from the vault at the common exit, 30 November 2026 at 20:09:59 UTC. "
        "Figures in USDS. Only the stress table adds extra costs.",
        "",
        "Profit splits into the discount captured at the entry NAV, NAV growth while holding, and interest. "
        "The last two columns come from an on-chain search over Curve quotes: the budget with the highest "
        "profit, and the largest budget that still breaks even.",
        "",
        "| Entry UTC | Shares | Discount to NAV | Discount captured | NAV growth | Interest | Profit | Return "
        "| Best budget → profit | Largest profitable budget |",
        "|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in best_rows(rows):
        t, a = replay(r, end, HEADLINE), attribution(r, end, HEADLINE)
        if profitable(r):
            best = replay(r, end)
            sized = f"{best.principal:,.0f} → {best.pnl:+,.2f} | {r['sizing']['breakeven']['budget']:,}"
        else:
            sized = "none | none"
        lines.append(f"| {r['utc'][:19]} | {t.shares:,.0f} | {discount(r, HEADLINE):.3%} | "
                     f"{a['discount']:+,.2f} | {a['accrual']:+,.2f} | {t.interest:,.2f} | "
                     f"{t.pnl:+,.2f} | {t.return_bps / 10000:.3%} | {sized} |")
    post = POST.isoformat()
    lines += [
        "",
        "## Best entry time in hindsight",
        "",
        "Every hour from 18 November to the exit, at three budgets. The best hour is an upper bound that no "
        "rule could be sure to hit. Hourly readings fall between the snapshots above, so the first hour after "
        "the announcement is about 20 minutes later than the 14:29:59 snapshot.",
        "",
        "| Budget | Best hour (UTC) | Profit | Discount | Best hour after the announcement | Profit |",
        "|---:|:---|---:|---:|:---|---:|",
    ]
    for size in HOURLY_SIZES:
        row, pnl, disc = best_hour(hourly, size, end)
        late, late_pnl, _ = best_hour(hourly, size, end, after=post)
        lines.append(f"| {size:,} | {row['utc'][:16]} | {pnl:+,.2f} | {disc:.2%} | {late['utc'][:16]} | "
                     f"{late_pnl:+,.2f} |")
    lines += [
        "",
        f"## Best hour of each day at {HEADLINE:,} USDS",
        "",
        "| Day | Best hour (UTC) | Profit | Discount |",
        "|:---|:---|---:|---:|",
    ]
    for day in sorted({r["utc"][:10] for r in hourly}):
        row, pnl, disc = best_hour([r for r in hourly if r["utc"].startswith(day)], HEADLINE, end)
        lines.append(f"| {day} | {row['utc'][11:16]} | {pnl:+,.2f} | {disc:.2%} |")
    lines += [
        "",
        "## Fixed budgets at 14:29:59 UTC",
        "",
        "Discount measures the quoted purchase price below the vault's value per share at entry. "
        "Return uses principal as denominator. Curve P&L sells the shares back on Curve at the exit.",
        "",
        "| Principal | Discount | Shares | Vault proceeds | Interest | Vault P&L | Return | Curve P&L |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in SIZES:
        t = replay(entry, end, s)
        alt = replay(entry, end, s, route="curve")
        lines.append(f"| {s:,} | {discount(entry, s):.3%} | {t.shares:,.2f} | {t.proceeds:,.2f} "
                     f"| {t.interest:,.2f} | {t.pnl:+,.2f} | {t.return_bps / 10000:.3%} | {alt.pnl:+,.2f} |")
    lines += [
        "", f"## Downside on {HEADLINE:,} USDS at 14:29:59 UTC", "",
        "Assume 20 bps of extra friction on principal and 50 USDS of fixed costs. "
        "Apply the haircut to vault proceeds. Hold time and debt cost stay fixed. "
        "Each hurdle pairs its loss with the zero-haircut gain.",
        "",
        "| Proceeds haircut | P&L | Break-even probability of full payment |",
        "|---:|---:|---:|",
    ]
    gain = replay(entry, end, HEADLINE, friction_bps=20, fixed_cost=50).pnl
    for h in [0, 200, 500, 1000, 2500, 10000]:
        pnl = replay(entry, end, HEADLINE, haircut_bps=h, friction_bps=20, fixed_cost=50).pnl
        threshold = f"{hurdle(gain, pnl):.2%}" if pnl < 0 else "n/a"
        lines.append(f"| {h / 100:.0f}% | {pnl:+,.2f} | {threshold} |")
    lines += [
        "", "## Raw observations", "",
        "Vault spare cash is the limit `maxWithdraw` applies to every holder: share value less "
        "outstanding loan debt and auction debt. The model's vault exit must fit inside it. "
        "The Curve pool's own limit is also capped by the shares it holds, "
        "so after repayment it shows the pool's balance rather than the vault's cash. "
        "Pool stUSDS is what Curve could sell. Each link opens the Ethereum block.",
        "",
        "| Block | UTC | USDS per share | Vault spare cash (USDS) | Curve pool's limit (USDS) "
        f"| Pool stUSDS | Discount at {HEADLINE:,} USDS |",
        "|---:|:---|---:|---:|---:|---:|---:|",
    ]
    for b, r in rows.items():
        lines.append(f"| [{b}](https://eth.blockscout.com/block/{b}) | {r['utc'][:19]} "
                     f"| {D(r['nav']) / UNIT:.6f} | {capacity(r):,.4f} | {D(r['max_withdraw']) / UNIT:,.4f} "
                     f"| {D(r['vault']['pool_shares']) / UNIT:,.0f} | {discount(r, HEADLINE):.3%} |")
    return "\n".join(lines) + "\n"


def build(rows):
    """Write every exhibit in docs/ from the data files."""
    pages = {
        "results.md": report(rows, load_hourly()),
        "crvusd.md": crvusd.report(crvusd.load()),
        "pharos.md": pharos.report(pharos.load(), rows, crvusd.load()),
        "yb_weth.md": yb.report(yb.load(), yb.load_llama()),
    }
    for name, text in pages.items():
        (ROOT / "docs" / name).write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="Recreate the checked-in exhibits")
    parser.add_argument("--entry", type=int, default=ENTRY)
    parser.add_argument("--exit", type=int, default=EXIT)
    parser.add_argument("--size", default=str(HEADLINE),
                        help="best, breakeven, target (50,000 shares) or a fixed budget: "
                             + ", ".join(map(str, SIZES)))
    parser.add_argument("--route", choices=["vault", "curve"], default="vault")
    parser.add_argument("--haircut-bps", type=D, default=0)
    parser.add_argument("--friction-bps", type=D, default=0)
    parser.add_argument("--fixed-cost", type=D, default=0)
    parser.add_argument("--cash", action="store_true", help="Omit Aave interest")
    args = parser.parse_args()
    rows = load()
    if args.build:
        build(rows)
        return
    if args.entry not in rows or args.exit not in rows:
        parser.error("Choose a sampled block in docs/results.md")
    size = int(args.size) if args.size.isdigit() else args.size
    try:
        t = replay(rows[args.entry], rows[args.exit], size, route=args.route,
                   haircut_bps=args.haircut_bps, friction_bps=args.friction_bps,
                   fixed_cost=args.fixed_cost, borrow=not args.cash)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"{args.entry} to {args.exit} via {args.route}, conditional on fills")
    print(f"{t.shares:,.4f} stUSDS shares")
    print(f"USDS proceeds {t.proceeds:,.2f} less principal {t.principal:,.2f}, "
          f"interest {t.interest:,.2f} and extra costs {t.costs:,.2f}")
    print(f"Modeled P&L {t.pnl:+,.2f} USDS ({t.return_bps:+,.2f} bps on principal)")
    parts = attribution(rows[args.entry], rows[args.exit], size, route=args.route,
                        haircut_bps=args.haircut_bps, friction_bps=args.friction_bps,
                        fixed_cost=args.fixed_cost, borrow=not args.cash)
    print("Attribution: " + ", ".join(f"{k.replace('_', ' ')} {v:+,.2f}" for k, v in parts.items()))


if __name__ == "__main__":
    main()
