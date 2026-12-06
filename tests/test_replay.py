import unittest
from decimal import Decimal as D

from research.chain import (BLOCKS, ENTRY, EXIT, REPAID, ROOT, SIZES, STEP, TARGET, UNIT,
                            exit_terms, size_pnl)
from research.model import (attribution, best_hour, capacity, delay_seconds, discount, hourly_trade, hurdle,
                            load, load_hourly, pool_limit_wei, purchase, replay)
from research.report import report


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load()
        cls.a, cls.b = cls.rows[ENTRY], cls.rows[EXIT]

    def test_snapshot_coverage(self):
        self.assertEqual(tuple(self.rows), BLOCKS)
        for row in self.rows.values():
            self.assertEqual(list(map(int, row["shares"])), list(SIZES))
            self.assertEqual(len(row["hash"]), 66)
            self.assertGreater(int(row["debt_index"]), 0)

    def test_fixed_shares_across_entries(self):
        for row in self.rows.values():
            self.assertEqual(purchase(row, "target")[1], TARGET)
            self.assertLess(int(row["target"]["shares_at_cent_less"]), TARGET * UNIT)
            self.assertGreaterEqual(int(row["target"]["shares"]), TARGET * UNIT)

    def test_accounting(self):
        t = replay(self.a, self.b, "target")
        self.assertEqual(t.principal, D("53876.94"))
        self.assertEqual(round(t.proceeds, 2), D("54975.46"))
        self.assertEqual(round(t.interest, 2), D("1.96"))
        self.assertEqual(round(t.pnl, 2), D("1096.56"))
        self.assertEqual(round(discount(self.a, "target")*100, 2), D("1.97"))
        self.assertEqual(round(t.return_bps, 2), D("203.53"))
        self.assertEqual(replay(self.a, self.b, borrow=False).interest, 0)
        best = replay(self.a, self.b)
        self.assertEqual(best.principal, 486433)
        self.assertEqual(round(best.pnl, 2), D("2492.61"))

    def test_latency(self):
        self.assertEqual(delay_seconds(self.a), 61)
        for block, pnl in [(26528850, "267.88"), (REPAID, "4.22")]:
            self.assertEqual(round(replay(self.rows[block], self.b, "target").pnl, 2), D(pnl))

    def test_exit_route(self):
        self.assertEqual(round(replay(self.a, self.b, "target", route="curve").pnl, 2), D("970.41"))
        with self.assertRaisesRegex(ValueError, "reverse quote"):
            replay(self.a, self.b, route="curve")
        self.assertEqual(round(replay(self.a, self.b, 500000, route="curve").pnl, 2), D("-5716.29"))
        self.assertEqual(round(replay(self.a, self.b, 500000).pnl, 2), D("2492.08"))

    def test_haircut(self):
        g, loss = [replay(self.a, self.b, "target", friction_bps=20, fixed_cost=50, haircut_bps=h).pnl
                   for h in (0, 1000)]
        self.assertEqual(round(loss, 2), D("-4558.74"))
        self.assertEqual(round(hurdle(g, loss), 4), D("0.8292"))

    def test_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "capacity"):
            replay(self.a, self.rows[REPAID], "target")
        with self.assertRaisesRegex(ValueError, "reverse quote"):
            replay(self.rows[26528725], self.b, 100000, route="curve")
        for kwargs in [dict(size=999), dict(haircut_bps=10001), dict(fixed_cost=-1), dict(route="other")]:
            with self.assertRaises(ValueError):
                replay(self.a, self.b, **kwargs)
        with self.assertRaises(ValueError):
            replay(self.b, self.a, "target")
        with self.assertRaisesRegex(ValueError, "common exit"):
            replay(self.a, self.rows[26535122])
        with self.assertRaisesRegex(ValueError, "No profitable size"):
            replay(self.rows[26530371], self.b)

    def test_generated_exhibits(self):
        self.assertEqual(report(self.rows, load_hourly()), (ROOT / "docs/results.md").read_text(encoding="utf-8"))

    def test_capacity_reconstruction(self):
        # The stored maxWithdraw(pool) must equal min(pool's assets, rebuilt vault spare cash).
        for row in self.rows.values():
            self.assertEqual(pool_limit_wei(row), int(row["max_withdraw"]))
        # After repayment the pool's limit is its own balance; the vault held far more cash.
        self.assertEqual(round(capacity(self.b)), 26384048)
        self.assertEqual(round(D(self.b["max_withdraw"]) / UNIT), 881703)
        self.assertEqual(capacity(self.rows[REPAID]), 0)

    def test_attribution(self):
        cases = [(self.a, {}), (self.rows[26441798], {}),
                 (self.a, dict(size="target", route="curve", haircut_bps=1000, friction_bps=20, fixed_cost=50))]
        for entry, scenario in cases:
            parts = attribution(entry, self.b, **scenario)
            self.assertEqual(sum(parts.values()), replay(entry, self.b, **scenario).pnl)
        parts = attribution(self.a, self.b, "target")
        self.assertEqual(round(parts["discount"], 2), D("1084.10"))
        self.assertEqual(round(parts["accrual"], 2), D("14.42"))
        # Most of the 18 November profit is NAV accrual, not the discount.
        early = attribution(self.rows[26441798], self.b, "target")
        self.assertGreater(early["accrual"], early["discount"])

    def test_size_search(self):
        # Every stored search result must hold on the stored quotes: a local peak at the best
        # budget and a sign change exactly one USDS above the largest profitable budget.
        terms = exit_terms(self.rows)
        for row in self.rows.values():
            if row["block"] >= EXIT:
                self.assertNotIn("sizing", row)
                continue
            z = row["sizing"]
            b = z["best"]["budget"]
            peak = size_pnl(int(z["best"]["shares"]), b, row, terms)
            self.assertGreaterEqual(peak, size_pnl(int(z["best"]["shares_minus"]), max(1, b - STEP), row, terms))
            self.assertGreaterEqual(peak, size_pnl(int(z["best"]["shares_plus"]), b + STEP, row, terms))
            if "breakeven" in z:
                e = z["breakeven"]
                self.assertGreaterEqual(size_pnl(int(e["shares"]), e["budget"], row, terms), 0)
                self.assertLess(size_pnl(int(e["shares_next"]), e["budget"] + 1, row, terms), 0)
            else:
                self.assertLess(peak, 0)

    def test_hourly(self):
        hourly = load_hourly()
        blocks = [r["block"] for r in hourly]
        self.assertEqual(blocks, sorted(set(blocks)))
        self.assertEqual(blocks[0], BLOCKS[0])
        self.assertLess(blocks[-1], EXIT)
        # The hourly reader agrees with the snapshot model where they share a block and a budget.
        first = hourly[0]
        pnl, disc = hourly_trade(first, 500000, self.b)
        self.assertEqual(round(pnl, 6), round(replay(self.rows[BLOCKS[0]], self.b, 500000).pnl, 6))
        self.assertEqual(round(disc, 9), round(discount(self.rows[BLOCKS[0]], 500000), 9))
        # After the announcement, one million USDS never makes money.
        late = [r for r in hourly if r["utc"] >= "2026-11-30T14:28:58"]
        self.assertTrue(all(hourly_trade(r, 1000000, self.b)[0] < 0 for r in late))

    def test_hindsight_figures(self):
        hourly = load_hourly()
        row, pnl, disc = best_hour(hourly, 500000, self.b)
        self.assertEqual(row["utc"][:16], "2026-11-22T15:17")
        self.assertEqual(round(pnl, 2), D("20237.46"))
        self.assertEqual(round(replay(self.a, self.b, 500000).pnl, 2), D("2492.08"))
