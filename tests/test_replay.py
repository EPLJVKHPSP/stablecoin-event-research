import unittest
from decimal import Decimal as D
from xml.etree import ElementTree

from research.chain import BLOCKS, ENTRY, EXIT, ROOT, SIZES, TARGET, UNIT
from research.model import delay_seconds, discount, hurdle, load, purchase, replay
from research.report import chart, report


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
            self.assertEqual(purchase(row)[1], TARGET)
            self.assertLess(int(row["target"]["shares_at_cent_less"]), TARGET * UNIT)
            self.assertGreaterEqual(int(row["target"]["shares"]), TARGET * UNIT)

    def test_accounting(self):
        t = replay(self.a, self.b)
        self.assertEqual(t.principal, D("53876.94"))
        self.assertEqual(round(t.proceeds, 2), D("54975.46"))
        self.assertEqual(round(t.interest, 2), D("1.96"))
        self.assertEqual(round(t.pnl, 2), D("1096.56"))
        self.assertEqual(round(discount(self.a)*100, 2), D("1.97"))
        self.assertEqual(round(t.return_bps, 2), D("203.53"))
        self.assertEqual(replay(self.a, self.b, borrow=False).interest, 0)

    def test_latency(self):
        self.assertEqual(delay_seconds(self.a), 61)
        for block, pnl in [(26528850, "267.88"), (26529715, "4.22")]:
            self.assertEqual(round(replay(self.rows[block], self.b).pnl, 2), D(pnl))

    def test_exit_route(self):
        self.assertEqual(round(replay(self.a, self.b, route="curve").pnl, 2), D("970.41"))
        self.assertEqual(round(replay(self.a, self.b, 500000, route="curve").pnl, 2), D("-5716.29"))
        self.assertEqual(round(replay(self.a, self.b, 500000).pnl, 2), D("2492.08"))

    def test_haircut(self):
        g, loss = [replay(self.a, self.b, friction_bps=20, fixed_cost=50, haircut_bps=h).pnl
                   for h in (0, 1000)]
        self.assertEqual(round(loss, 2), D("-4558.74"))
        self.assertEqual(round(hurdle(g, loss), 4), D("0.8292"))

    def test_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "capacity"):
            replay(self.a, self.rows[26529715])
        with self.assertRaisesRegex(ValueError, "reverse quote"):
            replay(self.rows[26528725], self.b, 100000, route="curve")
        for kwargs in [dict(size=999), dict(haircut_bps=10001), dict(fixed_cost=-1), dict(route="other")]:
            with self.assertRaises(ValueError):
                replay(self.a, self.b, **kwargs)
        with self.assertRaises(ValueError):
            replay(self.b, self.a)

    def test_generated_exhibits(self):
        self.assertEqual(report(self.rows), (ROOT / "docs/results.md").read_text(encoding="utf-8"))
        self.assertEqual(chart(self.rows), (ROOT / "docs/latency.svg").read_text(encoding="utf-8"))
        ElementTree.fromstring(chart(self.rows))
