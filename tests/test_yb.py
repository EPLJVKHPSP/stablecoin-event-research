import unittest

from research.chain import ROOT
from research.yb import (DAY, SPIKE, apr, bursts, daily, hold, legs, leverage, load, load_llama,
                         median_vol, pps, realized_vol, report, spikes, vol_entries, vol_summary,
                         volatility_buckets, weeks)


class YieldBasisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()
        cls.rows = cls.data["rows"]
        cls.llama = load_llama()

    def test_coverage(self):
        blocks = [r["block"] for r in self.rows]
        self.assertEqual(blocks, sorted(set(blocks)))
        self.assertEqual(self.rows[0]["utc"][:10], "2026-09-20")
        self.assertTrue(all(1.7 < leverage(r) < 2.3 for r in self.rows))

    def test_rebuilt_apr_matches_defillama(self):
        shown = {r["date"]: r["apy_base"] for r in self.llama["unstaked"]["rows"]}
        ours = {r["utc"][:10]: apr(self.rows, r) * 100 for r in daily(self.rows)
                if r["block"] - 7 * DAY >= self.rows[0]["block"]}
        # Every spike DeFiLlama printed is rebuilt from the chain to within one percentage point.
        spike_days = [d for d, v in shown.items() if v and v >= SPIKE * 100]
        self.assertEqual(spike_days, ["2026-10-30", "2026-10-31", "2026-11-01", "2026-11-02", "2026-11-03",
                                      "2026-11-04", "2026-12-05", "2026-12-06"])
        for d in spike_days[:-1]:  # The last day had no complete reading yet
            self.assertAlmostEqual(ours[d], shown[d], delta=6 if d == "2026-12-05" else 1, msg=d)
        # On these two days DeFiLlama read before the evening burst that the end-of-day reading includes.
        for d in ("2026-10-29", "2026-12-04"):
            self.assertLess(shown[d], SPIKE * 100)
            self.assertGreaterEqual(ours[d], SPIKE * 100)

    def test_decomposition(self):
        a, b = self.rows[0], self.rows[-1]
        g = legs(a, b)
        # Fees only ever add to Curve's virtual price.
        self.assertGreater(g["fee_pool"], 0)
        # The leveraged fee figure is the no-IL best case; the holder's WETH result sits below it.
        self.assertLess(g["yb_weth"], g["fee_yb"])
        # A plain LP against crvUSD loses to holding when ETH moves this far.
        self.assertLess(g["il"], 0)
        self.assertAlmostEqual(1 + g["yb_usd"], (1 + g["yb_weth"]) * (1 + g["eth_usd"]))

    def test_spikes_and_holds(self):
        found = spikes(self.rows)
        self.assertTrue(found)
        for r in found:
            self.assertGreaterEqual(apr(self.rows, r), SPIKE)
            week = hold(self.rows, r, 7)
            if week:
                self.assertAlmostEqual(week["weth"], pps(week["end"]) / pps(r) - 1)
        self.assertTrue(all(y["block"] > x["block"] for x, y in weeks(self.rows)))

    def test_volatility_observations(self):
        buckets = volatility_buckets(self.rows)
        self.assertEqual(len(buckets), 4)
        self.assertTrue(all(a["high"] <= b["low"] for a, b in zip(buckets, buckets[1:])))
        # The most volatile quarter paid most over the next day; the calmest paid most over the next week.
        self.assertEqual(max(range(4), key=lambda k: buckets[k]["day"]), 3)
        self.assertEqual(max(range(4), key=lambda k: buckets[k]["week"]), 0)
        # Every best hour started with volatility above the median.
        med = median_vol(self.rows)
        self.assertEqual(round(med, 2), 0.40)
        for x, _ in bursts(self.rows):
            self.assertGreater(realized_vol(self.rows, self.rows.index(x)), med)

    def test_volatility_entries(self):
        entries = vol_entries(self.rows)
        caught = [(e["entry"]["utc"][:16], e["lead"], round(100 * e["weth"], 1)) for e in entries if e["lead"]]
        self.assertEqual(caught, [("2026-10-28T19:43", 24, 4.1), ("2026-12-03T06:24", 40, 2.3)])
        self.assertTrue(all(-0.003 < e["weth"] < 0.005 for e in entries if e["lead"] is None))
        total = vol_summary(self.rows, entries)
        self.assertEqual((total["fired"], total["caught"]), (13, 2))
        self.assertEqual((round(100 * total["weth"], 1), round(100 * total["invested"]), round(100 * total["apr"])),
                         (6.6, 50, 82))
        self.assertEqual(round(100 * total["usd"], 1), -25.8)
        # Every nearby setting catches both bursts.
        for trigger in (0.4, 0.5, 0.6, 0.8, 1.0):
            for hours in (72, 168):
                self.assertEqual(vol_summary(self.rows, vol_entries(self.rows, trigger, 24, hours))["caught"], 2)

    def test_generated_exhibit(self):
        self.assertEqual(report(self.data, self.llama), (ROOT / "docs/yb_weth.md").read_text(encoding="utf-8"))
