"""Rebuild the GitHub exhibits, or run one custom replay from the command line."""
import argparse
from decimal import Decimal as D

from .chain import ENTRY, EXIT, ROOT, SIZES
from .model import delay_seconds, discount, hurdle, load, replay


def timings(rows):
    return [r for b, r in rows.items() if ENTRY <= b <= 26529715]


def report(rows):
    entry, end = rows[ENTRY], rows[EXIT]
    lines = [
        "# Buying 50,000 stUSDS",
        "",
        "Hold 50,000 stUSDS constant. Each entry requires a different amount of USDS. "
        "The model gives no credit for sub-cent residual shares.",
        "",
        "Each row describes an alternative decision in one episode. Figures in USDS. "
        "The common exit is 30 November 2026 at 20:09:59 UTC. "
        "All modeled trades include the historical USDS borrowing index. "
        "Only the stress table includes incremental costs.",
        "",
        "| Entry UTC | Cost (USDS) | Discount to NAV | Interest | Vault P&L | Curve P&L |",
        "|:---|---:|---:|---:|---:|---:|",
    ]
    for r in rows.values():
        if r["block"] >= EXIT:
            continue
        t = replay(r, end)
        alt = replay(r, end, route="curve")
        lines.append(f"| {r['utc'][:19]} | {t.principal:,.2f} | {discount(r):.3%} | "
                     f"{t.interest:,.2f} | {t.pnl:+,.2f} | {alt.pnl:+,.2f} |")
    lines += [
        "",
        "## Capacity check with different USDS budgets",
        "",
        "Entry at 14:29:59 UTC. Discount measures the quoted purchase price below "
        "the vault's accounting value per share at entry. Return uses principal as denominator.",
        "",
        "| Principal | Discount | Shares | Vault proceeds | Interest | Vault P&L | Return | Curve P&L |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in SIZES:
        t = replay(entry, end, s)
        alt = replay(entry, end, s, route="curve")
        lines.append(f"| {s:,} | {discount(entry,s):.3%} | {t.shares:,.2f} | {t.proceeds:,.2f} "
                     f"| {t.interest:,.2f} | {t.pnl:+,.2f} | {t.return_bps/10000:.3%} | {alt.pnl:+,.2f} |")
    lines += [
        "", "## Vault P&L by USDS budget and delay", "",
        "Delay starts at Sky’s public post. All blocks below precede the common exit. "
        "A later quote can improve. The snapshots do not identify the last profitable block.",
        "",
        "| UTC | Delay (s) | " + " | ".join(f"{s:,}" for s in SIZES) + " |",
        "|:---|---:|" + "---:|" * len(SIZES),
    ]
    for r in timings(rows):
        values = " | ".join(f"{replay(r,end,s).pnl:+,.0f}" for s in SIZES)
        lines.append(f"| {r['utc'][11:19]} | {delay_seconds(r):,} | {values} |")
    lines += [
        "", "## Downside on 50,000 stUSDS at 14:29:59 UTC", "",
        "Assume 20 bps of extra friction on principal and 50 USDS of fixed costs. "
        "Apply the haircut to vault proceeds. Hold time and debt cost stay fixed. "
        "Each hurdle pairs its loss with the zero-haircut gain.",
        "",
        "| Proceeds haircut | P&L | Break-even probability of full payment |",
        "|---:|---:|---:|",
    ]
    gain = replay(entry, end, friction_bps=20, fixed_cost=50).pnl
    for h in [0, 200, 500, 1000, 2500, 10000]:
        pnl = replay(entry, end, haircut_bps=h, friction_bps=20, fixed_cost=50).pnl
        threshold = f"{hurdle(gain,pnl):.2%}" if pnl < 0 else "n/a"
        lines.append(f"| {h/100:.0f}% | {pnl:+,.2f} | {threshold} |")
    lines += [
        "", "## Raw observations", "",
        "The pool’s withdrawal limit is a capacity proxy for an existing holder. "
        "A zero value rules out the modeled vault exit at that snapshot. "
        "Each link opens the Ethereum block.",
        "",
        "| Block | UTC | USDS per share | Holder limit (USDS) | Discount for 50,000 stUSDS |",
        "|---:|:---|---:|---:|---:|",
    ]
    for b, r in rows.items():
        lines.append(f"| [{b}](https://eth.blockscout.com/block/{b}) | {r['utc'][:19]} "
                     f"| {D(r['nav'])/10**18:.6f} | {D(r['max_withdraw'])/10**18:,.4f} "
                     f"| {discount(r):.3%} |")
    return "\n".join(lines) + "\n"


def chart(rows):
    """SVG bar chart with explicit values for GitHub light and dark themes."""
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 606" width="1040" height="606">',
             '<title>Modeled profit on 50,000 stUSDS by entry delay</title>',
             '<rect width="1040" height="606" fill="#f6f8fa"/>',
             '<g font-family="Arial, sans-serif" fill="#14283c">']

    def label(x, y, value, size=18, color="#14283c", anchor="start", weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                     f'font-weight="{weight}" fill="{color}">{value}</text>')

    label(30, 45, "Buying 50,000 stUSDS after the announcement", 30, weight=700)
    label(30, 78, "30 November 2026     /     Vault redemption at 20:09:59 UTC", 19)
    label(30, 127, "Entry delay", 17, weight=700)
    label(182, 127, "Cost in USDS", 17, weight=700)
    label(361, 127, "Modeled profit in USDS after interest", 17, weight=700)
    for i, r in enumerate(timings(rows)):
        y = 143 + i * 47
        m, sec = divmod(delay_seconds(r), 60)
        t = replay(r, rows[EXIT])
        label(30, y+26, f"{m}m {sec:02d}s")
        label(298, y+26, f"{t.principal:,.2f}", anchor="end")
        length = round(t.pnl * D("0.47"), 2)
        parts.append(f'<rect x="361" y="{y}" width="{length}" height="36" fill="#087d72"/>')
        label(374+length, y+26, f"+{t.pnl:,.2f}", 19, weight=700)
    label(30, 555, "Each row represents an alternative purchase of the same number of shares on Curve.", 17)
    label(30, 581, "Historical quotes exclude gas, collateral costs and competition for withdrawals.", 17)
    return "\n".join(parts + ["</g></svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="Recreate the checked-in exhibits")
    parser.add_argument("--entry", type=int, default=ENTRY)
    parser.add_argument("--exit", type=int, default=EXIT)
    parser.add_argument("--budget", choices=SIZES, type=int, help="Override the fixed share target with a USDS budget")
    parser.add_argument("--route", choices=["vault", "curve"], default="vault")
    parser.add_argument("--haircut-bps", type=D, default=0)
    parser.add_argument("--friction-bps", type=D, default=0)
    parser.add_argument("--fixed-cost", type=D, default=0)
    parser.add_argument("--cash", action="store_true", help="Omit Aave interest")
    args = parser.parse_args()
    rows = load()
    if args.build:
        (ROOT / "docs/results.md").write_text(report(rows), encoding="utf-8")
        (ROOT / "docs/latency.svg").write_text(chart(rows), encoding="utf-8")
        return
    if args.entry not in rows or args.exit not in rows:
        parser.error("Choose a sampled block in docs/results.md")
    try:
        t = replay(rows[args.entry], rows[args.exit], args.budget, route=args.route,
                   haircut_bps=args.haircut_bps, friction_bps=args.friction_bps,
                   fixed_cost=args.fixed_cost, borrow=not args.cash)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"{args.entry} to {args.exit} via {args.route}, conditional on fills")
    print(f"{t.shares:,.4f} stUSDS shares")
    print(f"USDS proceeds {t.proceeds:,.2f} less principal {t.principal:,.2f}, "
          f"interest {t.interest:,.2f} and extra costs {t.costs:,.2f}")
    print(f"Modeled P&L {t.pnl:+,.2f} USDS ({t.return_bps:+,.2f} bps on principal)")


if __name__ == "__main__":
    main()
