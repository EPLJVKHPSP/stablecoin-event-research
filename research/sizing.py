"""Find the most profitable and the largest still-profitable budget from on-chain quotes.

Curve quotes are concave in size, so modeled P&L as a function of the budget is
concave: it rises to one peak and then falls. A ternary search finds the peak and a
bisection beyond it finds the last budget that still breaks even. Budgets are whole
units of the funding token. Many searches run side by side so that each step needs
one batched RPC round trip.
"""


def search(count, evaluate, upper):
    """Return [(best, breakeven)] per search; breakeven is None when nothing is profitable.

    evaluate(points) takes [(index, budget)] and returns the P&L of each, in order.
    """
    lo, hi = [1] * count, [upper] * count
    while any(h - l > 2 for l, h in zip(lo, hi)):
        active = [i for i in range(count) if hi[i] - lo[i] > 2]
        points = []
        for i in active:
            third = (hi[i] - lo[i]) // 3
            points += [(i, lo[i] + third), (i, hi[i] - third)]
        values = evaluate(points)
        for k, i in enumerate(active):
            (_, m1), (_, m2) = points[2 * k], points[2 * k + 1]
            if values[2 * k] < values[2 * k + 1]:
                lo[i] = m1 + 1
            else:
                hi[i] = m2
    points = [(i, b) for i in range(count) for b in range(lo[i], hi[i] + 1)]
    values = evaluate(points)
    best = {}
    for (i, b), v in zip(points, values):
        if i not in best or v > best[i][1]:
            best[i] = (b, v)

    # Bisection for the last budget with P&L >= 0, above the peak.
    good = {i: best[i][0] for i in range(count) if best[i][1] >= 0}
    bad = {i: upper + 1 for i in good}
    while any(bad[i] - good[i] > 1 for i in good):
        active = [i for i in good if bad[i] - good[i] > 1]
        points = [(i, (good[i] + bad[i]) // 2) for i in active]
        for (i, b), v in zip(points, evaluate(points)):
            if v >= 0:
                good[i] = b
            else:
                bad[i] = b
    return [(best[i][0], good.get(i)) for i in range(count)]
