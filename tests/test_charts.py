import unittest
from xml.etree import ElementTree

from research import charts, crvusd, yb
from research.model import load, load_hourly

NAMES = ("stusds_timeline", "stusds_delay", "stusds_size", "crvusd_february", "crvusd_events", "crvusd_depth",
         "yb_timeline", "yb_signal", "yb_il", "yb_spikes")


class ChartTests(unittest.TestCase):
    """What each chart plots, checked against the README figures. Drawing needs matplotlib; these checks don't."""

    @classmethod
    def setUpClass(cls):
        cls.rows = load()
        cls.crv, cls.yb, cls.llama = crvusd.load(), yb.load(), yb.load_llama()

    def test_files(self):
        self.assertEqual(sorted(p.stem for p in charts.OUT.glob("*.svg")), sorted(NAMES))
        for name in NAMES:
            ElementTree.parse(charts.OUT / f"{name}.svg")

    def test_stusds(self):
        timeline = charts.stusds_timeline(self.rows, load_hourly())
        best = max(timeline, key=lambda p: p[1])
        self.assertEqual(best[0].strftime("%d %H:%M"), "22 15:17")
        self.assertAlmostEqual(best[1], 20237.46, places=2)
        delay = charts.stusds_delay(self.rows)
        self.assertEqual((delay[0][0], round(delay[0][1], 2)), (61, 2492.08))
        self.assertAlmostEqual(delay[-1][1], -665.06, places=2)
        _, best, edge = charts.stusds_size(self.rows)
        self.assertEqual((best[0], round(best[1], 2), edge[0]), (486433, 2492.61, 1146974))

    def test_crvusd(self):
        prices, signals, entry, exit_at = charts.crvusd_february(self.crv)
        self.assertEqual(entry.strftime("%d %b %H:%M"), "31 Jan 18:44")
        self.assertEqual(exit_at.strftime("%d %b %H:%M"), "02 Feb 14:59")
        self.assertAlmostEqual(min(p[1] for p in prices), 0.9814, places=4)
        self.assertEqual(max(s[1] for s in signals), 33.75)
        lows = {name: round(min(p for _, p in points), 4) for name, points in charts.crvusd_events(self.crv)}
        self.assertEqual(lows["2026-02 pressure"], 0.9814)
        depth = {pool: round(big, 2) for pool, _, big in charts.crvusd_depth(self.crv)}
        self.assertEqual(depth, {"USDC": 0.85, "USDT": 0.61, "pyUSD": 0.99, "frxUSD": 0.82})

    def test_yb(self):
        hourly, published, bursts = charts.yb_timeline(self.yb, self.llama)
        self.assertEqual(len(hourly), len(self.yb["rows"]))
        self.assertEqual(round(max(a for _, a in published)), 817)
        self.assertEqual(bursts[0][0].strftime("%d %b"), "29 Oct")
        _, _, entries, _ = charts.yb_signal(self.yb)
        self.assertEqual([e[0].strftime("%d %b") for e in entries if e[3]], ["28 Oct", "03 Dec"])
        il = dict(charts.yb_il(self.yb))
        self.assertEqual(round(100 * il["Impermanent loss, plain LP"], 1), -4.8)
        self.assertEqual(round(100 * il["yb-WETH in WETH (advertised basis)"], 1), 6.2)
        self.assertEqual(round(100 * il["yb-WETH in dollars"], 1), -42.6)
        spikes = {d: (round(100 * w, 1), round(100 * u, 1)) for d, _, w, u in charts.yb_spikes(self.yb, self.llama)}
        self.assertEqual(spikes["2026-10-30"], (0.0, -26.0))
        self.assertEqual(spikes["2026-11-04"], (2.0, -41.3))


if __name__ == "__main__":
    unittest.main()
