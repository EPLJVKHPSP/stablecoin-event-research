"""Charts for the README and docs/, drawn with matplotlib.

    .venv/bin/python -m research.charts      # writes docs/charts/*.svg

matplotlib is needed only here (pip install -r requirements-charts.txt). Each chart has a series()
function that reads the data with the standard library, so the tests can check what is plotted
without drawing anything.
"""
from datetime import datetime

from . import crvusd, yb
from .chain import ENTRY, EXIT, REPAID, ROOT, SIZES
from .model import POST, delay_seconds, hourly_trade, load, load_hourly, replay
from .report import HEADLINE, timings

OUT = ROOT / "docs" / "charts"

# Reference palette, light mode: categorical slots 1-3, and the blue/red diverging pair for gain and loss.
BLUE, ORANGE, AQUA, RED = "#257de0", "#f47230", "#00b894", "#ec4647"
TEXT, MUTED, GRID, SHADE = "#191919", "#666666", "#e6e6e6", "#f2f2f2"


def when(text):
    return datetime.fromisoformat(text)


# --- Series: what each chart plots, from the data files only ---

def stusds_timeline(rows, hourly):
    end = rows[EXIT]
    out = [(when(r["utc"]),) + hourly_trade(r, HEADLINE, end) for r in hourly]
    return [(t, float(p), float(d)) for t, p, d in out]


def stusds_delay(rows):
    return [(delay_seconds(r), float(replay(r, rows[EXIT], HEADLINE).pnl)) for r in timings(rows)]


def delay_label(seconds, block):
    hours, minutes = divmod(round(seconds / 60), 60)
    text = f"{hours} h {minutes} min" if hours else f"{minutes} min"
    if block == REPAID:
        return text + ", one block after repayment"
    if block == REPAID - 2:
        return text + ", just before repayment"
    return text


def stusds_size(rows):
    """Profit at the rule's entry for every measured budget, plus the searched best and break-even."""
    entry, end = rows[ENTRY], rows[EXIT]
    points = [(float(s), float(replay(entry, end, s).pnl)) for s in SIZES]
    best = replay(entry, end, "best")
    edge = replay(entry, end, "breakeven")
    points += [(float(best.principal), float(best.pnl)), (float(edge.principal), float(edge.pnl))]
    return sorted(points), (float(best.principal), float(best.pnl)), (float(edge.principal), float(edge.pnl))


def crvusd_february(data):
    feb = next(e for e in data["events"] if e["name"] == "2026-02 pressure")
    prices = [(when(s["utc"]), crvusd.price(s, "usdc"), crvusd.price(s, "usdt")) for s in feb["samples"]]
    signals = [(when(g["utc"]), crvusd.keeper_debt(g) / 1e6, crvusd.crvusd_share(g), crvusd.borrow_apr(g))
               for g in feb["signals"]]
    times = {s["block"]: when(s["utc"]) for s in feb["samples"]}
    return prices, signals, times[feb["trade"]["entry"]], times[feb["trade"]["exit"]]


def crvusd_events(data):
    """Each window's hourly price, as hours from its start."""
    out = []
    for e in data["events"]:
        start = when(e["samples"][0]["utc"])
        out.append((e["name"], [((when(s["utc"]) - start).total_seconds() / 86400, crvusd.price(s))
                                for s in e["samples"]]))
    return out


def crvusd_depth(data):
    return [(r["pool"], r["spot"], r["headline"]) for r in crvusd.now_rows(data["now"])]


def yb_timeline(data, llama):
    rows = data["rows"]
    first = rows[0]
    hourly = [(when(r["utc"]), yb.pps(r), 100 * yb.pps(r) * yb.eth(r) / (yb.pps(first) * yb.eth(first)),
               100 * yb.eth(r) / yb.eth(first)) for r in rows]
    published = [(when(r["date"] + "T12:00:00+00:00"), r["apy_base"] or 0.0) for r in llama["unstaked"]["rows"]]
    bursts = [(when(a["utc"]), when(b["utc"])) for a, b in yb.bursts(rows)]
    return hourly, published, bursts


def yb_signal(data):
    rows = data["rows"]
    vol = [(when(r["utc"]), 100 * yb.realized_vol(rows, i)) for i, r in enumerate(rows) if i >= 24]
    share = [(when(r["utc"]), yb.pps(r)) for r in rows]
    entries = [(when(e["entry"]["utc"]), when(e["exit"]["utc"]), e["weth"], e["lead"] is not None)
               for e in yb.vol_entries(rows)]
    bursts = [(when(a["utc"]), when(b["utc"])) for a, b in yb.bursts(rows)]
    return vol, share, entries, bursts


def yb_il(data):
    g = yb.legs(data["rows"][0], data["rows"][-1])
    return [
        ("Fees only, plain Curve LP", g["fee_pool"]),
        (f"Fees only, at yb-WETH's {g['leverage']:.1f}x leverage", g["fee_yb"]),
        ("Impermanent loss, plain LP", g["il"]),
        ("Plain LP against holding its coins", g["vs_hodl"]),
        ("yb-WETH in WETH (advertised basis)", g["yb_weth"]),
        ("yb-WETH in dollars", g["yb_usd"]),
    ]


def yb_spikes(data, llama):
    rows = data["rows"]
    shown = {r["date"]: r["apy_base"] for r in llama["unstaked"]["rows"]}
    out = []
    for r in yb.spikes(rows):
        month = yb.hold(rows, r, 30)
        if month and shown.get(r["utc"][:10], 0) >= 100 * yb.SPIKE:
            out.append((r["utc"][:10], shown[r["utc"][:10]], month["weth"], month["usd"]))
    return out


# --- Drawing ---

def setup():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "font.family": "DejaVu Sans", "font.size": 10, "text.color": TEXT,
        "axes.edgecolor": "#bdbdbd", "axes.linewidth": 0.8, "axes.labelcolor": MUTED, "axes.labelsize": 9.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.axisbelow": True, "xtick.color": MUTED, "ytick.color": MUTED,
        "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "legend.frameon": False, "legend.fontsize": 8.5,
        "lines.linewidth": 2, "svg.hashsalt": "stablecoin-pressure-points", "svg.fonttype": "path",
    })
    return plt


def titled(fig, title, subtitle, source):
    fig.text(0.012, 0.985, title, fontsize=13.5, fontweight="bold", va="top", ha="left", color=TEXT)
    fig.text(0.012, 0.935, subtitle, fontsize=9.5, va="top", ha="left", color=MUTED)
    fig.text(0.012, 0.012, source, fontsize=7.5, va="bottom", ha="left", color=MUTED)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, format="svg", metadata={"Date": None})


def date_axis(ax, fmt="%d %b"):
    import matplotlib.dates as mdates
    ax.xaxis.set_major_formatter(mdates.DateFormatter(fmt))


def money(x, _=None):
    return f"{x:+,.0f}" if x else "0"


def draw_stusds_timeline(plt, rows, hourly):
    from matplotlib.ticker import FuncFormatter, PercentFormatter
    data = stusds_timeline(rows, hourly)
    t, pnl, disc = zip(*data)
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True, height_ratios=(3, 2))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.84, bottom=0.1, hspace=0.12)
    top.plot(t, pnl, color=BLUE)
    top.axhline(0, color="#9e9e9e", linewidth=0.8)
    top.yaxis.set_major_formatter(FuncFormatter(money))
    top.set_ylabel("Profit if bought that hour (USDS)")
    best = max(data, key=lambda d: d[1])
    top.scatter([best[0]], [best[1]], s=40, color=BLUE, zorder=3, edgecolor="white", linewidth=1.5)
    top.annotate(f"Best hour, {best[0]:%d %b %H:%M}\n{best[1]:+,.0f} USDS", (best[0], best[1]),
                 xytext=(-10, 0), textcoords="offset points", fontsize=8.5, ha="right", va="center")
    rule = float(replay(rows[ENTRY], rows[EXIT], HEADLINE).pnl)
    entry = when(rows[ENTRY]["utc"])
    top.scatter([entry], [rule], s=40, color=ORANGE, zorder=3, edgecolor="white", linewidth=1.5)
    top.annotate(f"Rule: buy 61 s after the deal\n{rule:+,.0f} USDS", (entry, rule), xytext=(-10, 30),
                 textcoords="offset points", fontsize=8.5, ha="right", arrowprops=dict(arrowstyle="-", color=MUTED))
    bottom.plot(t, [100 * d for d in disc], color=BLUE)
    bottom.axhline(0, color="#9e9e9e", linewidth=0.8)
    bottom.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    bottom.set_ylabel("Discount to NAV")
    for ax in (top, bottom):
        for x, label, side in ((when("2026-11-23T13:59:59+00:00"), " Search for buyers", "left"),
                               (POST, "Deal announced ", "right")):
            ax.axvline(x, color=MUTED, linewidth=0.8, linestyle=(0, (3, 3)))
            if ax is top:
                ax.text(x, ax.get_ylim()[1], label, fontsize=8, color=MUTED, va="top", ha=side)
    date_axis(bottom)
    titled(fig, "stUSDS: the discount paid most before anything was signed",
           f"{HEADLINE:,} USDS bought on Curve at each hour, redeemed from the vault at 20:09 UTC on 30 November",
           "Source: Ethereum archive reads, data/stusds_hourly.json. Hindsight: the exit was known only afterwards.")
    save(fig, "stusds_timeline.svg")


def draw_stusds_delay(plt, rows):
    from matplotlib.ticker import FuncFormatter
    data = stusds_delay(rows)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    fig.subplots_adjust(left=0.27, right=0.95, top=0.8, bottom=0.12)
    labels = [delay_label(s, r["block"]) for (s, _), r in zip(data, timings(rows))]
    values = [v for _, v in data]
    y = range(len(data))[::-1]
    ax.barh(list(y), values, height=0.62, color=[BLUE if v >= 0 else RED for v in values])
    ax.set_yticks(list(y), labels)
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    ax.axvline(0, color="#9e9e9e", linewidth=0.8)
    ax.xaxis.set_major_formatter(FuncFormatter(money))
    ax.set_xlabel("Profit after Aave interest (USDS)")
    span = max(abs(v) for v in values)
    for yi, v in zip(y, values):
        ax.text(v + (0.015 if v >= 0 else -0.015) * span, yi, f"{v:+,.2f}", va="center",
                ha="left" if v >= 0 else "right", fontsize=8.5, color=TEXT)
    ax.set_xlim(-span * 0.45, span * 1.18)
    ax.set_ylabel("Bought this long after the announcement")
    titled(fig, "stUSDS: speed decided the trade after the announcement",
           f"{HEADLINE:,} USDS bought on Curve at each delay, redeemed from the vault at 20:09 UTC on 30 November",
           "Source: Ethereum archive reads, data/snapshots.json. Excludes gas, ordering and competing withdrawals.")
    save(fig, "stusds_delay.svg")


def draw_stusds_size(plt, rows):
    from matplotlib.ticker import FuncFormatter
    points, best, edge = stusds_size(rows)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.8, bottom=0.13)
    x, y = zip(*points)
    measured = [(a, b) for a, b in points if a <= best[0] + 20_000]
    ax.plot(*zip(*measured), color=BLUE, linewidth=1.2, alpha=0.55)
    ax.plot([measured[-1][0], edge[0]], [measured[-1][1], edge[1]], color=MUTED, linewidth=1, linestyle=(0, (2, 3)))
    ax.text((measured[-1][0] + edge[0]) / 2, (measured[-1][1] + edge[1]) / 2, "no quotes stored in between  ",
            fontsize=8, color=MUTED, ha="right", va="top", rotation=-14)
    ax.scatter(x, y, s=30, color=BLUE, zorder=3, edgecolor="white", linewidth=1.2)
    ax.axhline(0, color="#9e9e9e", linewidth=0.8)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v / 1e3:,.0f}k"))
    ax.yaxis.set_major_formatter(FuncFormatter(money))
    ax.set_xlabel("Budget (USDS)")
    ax.set_ylabel("Profit (USDS)")
    ax.annotate(f"Most profitable: {best[0]:,.0f} → {best[1]:+,.2f}\nREADME example: 500,000 → "
                f"{dict(points)[500000.0]:+,.2f}", best, xytext=(0, 16), textcoords="offset points", ha="center",
                fontsize=8.5)
    ax.annotate(f"Largest still profitable: {edge[0]:,.0f}", edge, xytext=(-8, 16), textcoords="offset points",
                ha="right", fontsize=8.5, arrowprops=dict(arrowstyle="-", color=MUTED))
    ax.set_ylim(-400, best[1] * 1.3)
    titled(fig, "stUSDS: size is the binding limit",
           "Profit by budget at 14:29:59 UTC, 61 seconds after the announcement; points are measured Curve quotes",
           "Source: Ethereum archive reads and the on-chain size search, data/snapshots.json.")
    save(fig, "stusds_size.svg")


def draw_crvusd_february(plt, data):
    from matplotlib.ticker import PercentFormatter
    prices, signals, entry, exit_at = crvusd_february(data)
    fig, axes = plt.subplots(4, 1, figsize=(10, 8.4), sharex=True, height_ratios=(3, 1.6, 1.6, 1.6))
    fig.subplots_adjust(left=0.1, right=0.86, top=0.885, bottom=0.07, hspace=0.18)
    t, usdc, usdt = zip(*prices)
    ax = axes[0]
    ax.plot(t, usdc, color=BLUE, label="crvUSD/USDC pool")
    ax.plot(t, usdt, color=ORANGE, label="crvUSD/USDT pool", linewidth=1.5)
    ax.axhline(crvusd.ENTRY_BELOW, color=MUTED, linewidth=0.8, linestyle=(0, (3, 3)))
    ax.axhline(crvusd.EXIT_ABOVE, color=MUTED, linewidth=0.8, linestyle=(0, (1, 2)))
    ax.text(t[-1], crvusd.ENTRY_BELOW, "  buy at 0.99", fontsize=8, color=MUTED, va="center")
    ax.text(t[-1], crvusd.EXIT_ABOVE, "  sell at 0.9975", fontsize=8, color=MUTED, va="top")
    ax.set_ylabel("Price per crvUSD\n(10,000 sold)")
    ax.legend(loc="lower left")
    t2, keepers, share, rate = zip(*signals)
    panels = ((axes[1], keepers, "PegKeeper crvUSD\n(millions)", None),
              (axes[2], [100 * s for s in share], "USDC pool\ncrvUSD share", PercentFormatter(decimals=0)),
              (axes[3], [100 * r for r in rate], "Borrow rate", PercentFormatter(decimals=0)))
    for ax, values, label, fmt in panels:
        ax.plot(t2, values, color=BLUE, drawstyle="steps-post")
        ax.set_ylabel(label)
        if fmt:
            ax.yaxis.set_major_formatter(fmt)
    for ax in axes:
        ax.axvspan(entry, exit_at, color=SHADE, zorder=0)
    axes[0].text(entry, max(usdc), " rule's trade", fontsize=8, color=MUTED, va="top")
    date_axis(axes[-1])
    titled(fig, "crvUSD, February 2026: the defenses ran out before the drop",
           "PegKeepers emptied about 36 hours before the price fell 1%; borrow rates then pulled it back. "
           "Shaded: the rule's buy to sell.",
           "Source: Ethereum archive reads every hour (price) and six hours (signals), data/crvusd.json.")
    save(fig, "crvusd_february.svg")


def draw_crvusd_events(plt, data):
    series = crvusd_events(data)
    fig, axes = plt.subplots(1, len(series), figsize=(11, 3.9), sharey=True)
    fig.subplots_adjust(left=0.075, right=0.985, top=0.7, bottom=0.15, wspace=0.08)
    for ax, (name, points) in zip(axes, series):
        x, y = zip(*points)
        ax.plot(x, y, color=BLUE, linewidth=1.4)
        ax.axhline(crvusd.ENTRY_BELOW, color=RED, linewidth=0.9, linestyle=(0, (3, 3)))
        low = min(y)
        ax.set_title(f"{name}\nlow {low:.4f}", fontsize=8.5, loc="left", color=TEXT)
        ax.set_xlabel("Days into window")
    axes[0].set_ylim(0.978, 1.003)
    axes[0].set_ylabel("Price per crvUSD")
    axes[0].text(0.3, crvusd.ENTRY_BELOW, "0.99: buy", fontsize=7.5, color=RED, va="bottom")
    titled(fig, "crvUSD: only one of five stress events was a tradeable discount",
           "Hourly sale price in the crvUSD/USDC PegKeeper pool; June 2024 briefly traded above 1.10, off the scale",
           "Source: Ethereum archive reads, data/crvusd.json.")
    save(fig, "crvusd_events.svg")


def draw_crvusd_depth(plt, data):
    rows = crvusd_depth(data)
    fig, ax = plt.subplots(figsize=(10, 3.6))
    fig.subplots_adjust(left=0.1, right=0.95, top=0.68, bottom=0.17)
    y = list(range(len(rows)))[::-1]
    for yi, (pool, spot, big) in zip(y, rows):
        ax.plot([big, spot], [yi, yi], color=GRID, linewidth=3, zorder=1)
        ax.scatter([spot], [yi], s=60, color=BLUE, zorder=3, edgecolor="white", linewidth=1.5)
        ax.scatter([big], [yi], s=60, color=ORANGE, zorder=3, edgecolor="white", linewidth=1.5)
        ax.text(big - 0.006, yi, f"{big:.3f}", ha="right", va="center", fontsize=8.5)
        ax.text(spot + 0.006, yi, f"{spot:.4f}", ha="left", va="center", fontsize=8.5)
    ax.set_yticks(y, [r[0] + " pool" for r in rows])
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0.55, 1.03)
    ax.set_xlabel("Stablecoin received per crvUSD sold")
    ax.scatter([], [], s=60, color=BLUE, label=f"Selling {crvusd.SPOT:,} crvUSD")
    ax.scatter([], [], s=60, color=ORANGE, label=f"Selling {crvusd.HEADLINE:,} crvUSD")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=2)
    now = data["now"]
    titled(fig, "crvUSD today: a small quote hides how little depth is left",
           f"Every PegKeeper pool at {now['utc'][:16].replace('T', ' ')} UTC, block {now['block']:,}; "
           "PegKeepers hold nothing to defend the price",
           "Source: Ethereum archive reads, data/crvusd.json.")
    save(fig, "crvusd_depth.svg")


def draw_yb_timeline(plt, data, llama):
    from matplotlib.dates import date2num
    hourly, published, bursts = yb_timeline(data, llama)
    fig, axes = plt.subplots(3, 1, figsize=(10, 7.6), sharex=True, height_ratios=(2, 1.6, 1.8))
    fig.subplots_adjust(left=0.1, right=0.88, top=0.875, bottom=0.07, hspace=0.16)
    days, apr = zip(*published)
    ax = axes[0]
    ax.bar(days, apr, width=0.75, color=ORANGE)
    ax.set_ylabel("DeFiLlama APR (%)")
    top = max(published, key=lambda p: p[1])
    ax.annotate(f"{top[1]:.0f}%", top, xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8.5)
    t, share, yb_usd, eth = zip(*hourly)
    axes[1].plot(t, share, color=BLUE)
    axes[1].set_ylabel("WETH per\nyb-WETH share")
    axes[2].plot(t, eth, color=MUTED, linewidth=1.4)
    axes[2].plot(t, yb_usd, color=BLUE)
    axes[2].text(t[-1], eth[-1], "  ETH", fontsize=8.5, va="top", color=TEXT)
    axes[2].text(t[-1], yb_usd[-1], "  yb-WETH\n  in dollars", fontsize=8.5, va="bottom", color=TEXT)
    axes[2].set_ylabel("Value in dollars\n(20 Sep = 100)")
    for ax in axes:
        for a, b in bursts:
            ax.axvspan(date2num(a), date2num(b), color="#b6d5f8", alpha=0.7, zorder=0, linewidth=2.5)
    axes[1].text(bursts[0][0], max(share), "bursts ", fontsize=8, color=BLUE, ha="right", va="top")
    date_axis(axes[-1])
    titled(fig, "yb-WETH: the APR printed after the yield was earned",
           "Share value jumped in a few hours of ETH swings (shaded); the 7-day APR then showed 700%+ for a week. "
           "In dollars, holders still fell with ETH.",
           "Source: Ethereum archive reads every hour, data/yb_weth.json; DeFiLlama yields API, "
           "data/defillama_yb_weth.json.")
    save(fig, "yb_timeline.svg")


def draw_yb_signal(plt, data):
    from matplotlib.dates import date2num
    from matplotlib.ticker import PercentFormatter
    vol, share, entries, bursts = yb_signal(data)
    summary = yb.vol_summary(data["rows"], yb.vol_entries(data["rows"]))
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(10, 6.6), sharex=True, height_ratios=(1.4, 1))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.85, bottom=0.08, hspace=0.12)
    t, v = zip(*vol)
    top.plot(t, v, color=MUTED, linewidth=1.1)
    top.axhline(100 * yb.VOL_TRIGGER, color=ORANGE, linewidth=1, linestyle=(0, (3, 3)))
    top.text(t[250], 100 * yb.VOL_TRIGGER + 4, f"trigger {yb.VOL_TRIGGER:.0%}", fontsize=8, color=TEXT,
             ha="left", va="bottom")
    top.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    top.set_ylabel("ETH volatility,\ntrailing 24 hours")
    for start, end, weth, caught in entries:
        for ax in (top, bottom):
            ax.axvspan(date2num(start), date2num(end), color="#fde3d6" if caught else SHADE, zorder=0, linewidth=0)
        y = 100 * yb.VOL_TRIGGER
        top.scatter([start], [y], s=36, marker="^", color=ORANGE if caught else MUTED, zorder=3,
                    edgecolor="white", linewidth=1)
        if caught:
            top.annotate(f"entry {start:%d %b %H:%M}\n{weth:+.1%} in 3 days", (start, y), xytext=(-6, 40),
                         textcoords="offset points", ha="right", fontsize=8.5,
                         arrowprops=dict(arrowstyle="-", color=MUTED))
    t2, s2 = zip(*share)
    bottom.plot(t2, s2, color=BLUE)
    for a, b in bursts:
        bottom.axvline(date2num(a), color=BLUE, linewidth=0.6, alpha=0.5)
    bottom.set_ylabel("WETH per\nyb-WETH share")
    date_axis(bottom)
    titled(fig, "yb-WETH: rising ETH volatility came before both bursts",
           f"Enter when volatility crosses {yb.VOL_TRIGGER:.0%} after a calm day, hold 3 days (shaded): "
           f"{summary['fired']} entries, {summary['weth']:+.1%} in WETH, invested {summary['invested']:.0%} "
           "of the time",
           "Source: Ethereum archive reads every hour, data/yb_weth.json. Trigger and hold picked with these "
           "bursts in view; in-sample only.")
    save(fig, "yb_signal.svg")


def draw_yb_il(plt, data):
    from matplotlib.ticker import PercentFormatter
    items = yb_il(data)
    fig, ax = plt.subplots(figsize=(10, 4.2))
    fig.subplots_adjust(left=0.3, right=0.95, top=0.78, bottom=0.13)
    y = list(range(len(items)))[::-1]
    values = [100 * v for _, v in items]
    ax.barh(y, values, height=0.6, color=[BLUE if v >= 0 else RED for v in values])
    ax.set_yticks(y, [name for name, _ in items])
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    ax.axvline(0, color="#9e9e9e", linewidth=0.8)
    ax.xaxis.set_major_formatter(PercentFormatter(decimals=0))
    for yi, v in zip(y, values):
        ax.text(v + (0.8 if v >= 0 else -0.8), yi, f"{v:+.1f}%", va="center", ha="left" if v >= 0 else "right",
                fontsize=8.5)
    ax.set_xlim(min(values) - 9, max(values) + 6)
    ax.set_xlabel("Return over the period")
    rows = data["rows"]
    titled(fig, "yb-WETH with and without impermanent loss",
           f"{rows[0]['utc'][:10]} to {rows[-1]['utc'][:10]}: fees cancelled a plain LP's IL; "
           "yb-WETH kept its fees but not its dollars",
           "Source: Ethereum archive reads, data/yb_weth.json. Fees from Curve's virtual price.")
    save(fig, "yb_il.svg")


def draw_yb_spikes(plt, data, llama):
    from matplotlib.ticker import PercentFormatter
    items = yb_spikes(data, llama)
    fig, ax = plt.subplots(figsize=(10, 4.2))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.76, bottom=0.17)
    x = list(range(len(items)))
    width = 0.36
    weth = [100 * i[2] for i in items]
    usd = [100 * i[3] for i in items]
    ax.bar([i - width / 2 for i in x], weth, width, color=BLUE, label="in WETH")
    ax.bar([i + width / 2 for i in x], usd, width, color=RED, label="in dollars")
    for i, (w, u) in enumerate(zip(weth, usd)):
        ax.text(i - width / 2, w + (0.8 if w >= 0 else -0.8), f"{w:+.1f}%", ha="center",
                va="bottom" if w >= 0 else "top", fontsize=8)
        ax.text(i + width / 2, u - 0.8, f"{u:+.1f}%", ha="center", va="top", fontsize=8)
    ax.set_xticks(x, [f"{datetime.fromisoformat(d):%d %b}\nAPR {a:.0f}%" for d, a, _, _ in items])
    ax.axhline(0, color="#9e9e9e", linewidth=0.8)
    ax.yaxis.set_major_formatter(PercentFormatter(decimals=0))
    ax.set_ylim(min(usd) - 8, 6)
    ax.set_ylabel("Next 30 days")
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1.0), ncols=2)
    titled(fig, "yb-WETH: buying on the 700% APR earned nothing",
           "Return over the 30 days after each day DeFiLlama showed 100% or more",
           "Source: Ethereum archive reads, data/yb_weth.json; DeFiLlama yields API, data/defillama_yb_weth.json.")
    save(fig, "yb_spikes.svg")


def build():
    plt = setup()
    rows, hourly = load(), load_hourly()
    crv, ybd, llama = crvusd.load(), yb.load(), yb.load_llama()
    draw_stusds_timeline(plt, rows, hourly)
    draw_stusds_delay(plt, rows)
    draw_stusds_size(plt, rows)
    draw_crvusd_february(plt, crv)
    draw_crvusd_events(plt, crv)
    draw_crvusd_depth(plt, crv)
    draw_yb_timeline(plt, ybd, llama)
    draw_yb_signal(plt, ybd)
    draw_yb_il(plt, ybd)
    draw_yb_spikes(plt, ybd, llama)
    plt.close("all")


if __name__ == "__main__":
    build()
