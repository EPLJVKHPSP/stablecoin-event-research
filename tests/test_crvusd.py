import unittest

from research.chain import ROOT
from research.crvusd import (EVENTS, HEADLINE, HEADLINE_POOL, POOLS, RULES, SIZES, SPOT_CHECKS, STEP,
                             best_timing, episode, headline, load, pnl, report, rule_stats, spot_low,
                             summary, timing_pnl)


class CrvusdTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()
        cls.events = cls.data["events"]
        cls.feb = next(e for e in cls.events if e["name"] == "2026-02 pressure")

    def test_coverage(self):
        self.assertEqual([e["name"] for e in self.events], [e["name"] for e in EVENTS])
        for e in self.events:
            blocks = [s["block"] for s in e["samples"]]
            self.assertEqual(blocks, sorted(set(blocks)))
            self.assertEqual([s["utc"] for s in e["samples"]], sorted(s["utc"] for s in e["samples"]))
            self.assertTrue({g["block"] for g in e["signals"]} <= set(blocks))
        self.assertEqual([c["name"] for c in self.data["spot_checks"]], [c["name"] for c in SPOT_CHECKS])

    def test_rule_entries(self):
        # The stored trade must be exactly what the fixed rule picks from the stored prices.
        for e in self.events:
            found = episode(e["samples"])
            if "trade" in e:
                self.assertEqual(found, (e["trade"]["entry"], e["trade"]["exit"]))
            else:
                self.assertIsNone(found)
        self.assertEqual([e["name"] for e in self.events if "trade" in e], ["2026-02 pressure"])

    def test_size_search(self):
        for name in POOLS:
            t = self.feb["trade"]["pools"][name]
            i0, i1 = int(t["index0"]), int(t["index1"])
            value = lambda item: pnl(item["budget"], int(item["proceeds"]), i0, i1)
            self.assertEqual(t["best_plus"]["budget"], t["best"]["budget"] + STEP)
            self.assertGreaterEqual(value(t["best"]), value(t["best_minus"]))
            self.assertGreaterEqual(value(t["best"]), value(t["best_plus"]))
            self.assertGreaterEqual(value(t["breakeven"]), 0)
            self.assertLess(value(t["breakeven_next"]), 0)
            self.assertEqual(t["breakeven_next"]["budget"], t["breakeven"]["budget"] + 1)

    def test_timing(self):
        rows = self.feb["timing"]
        exit_block = self.feb["trade"]["exit"]
        self.assertTrue(all(r["block"] < exit_block for r in rows))
        self.assertIn(self.feb["trade"]["entry"], [r["block"] for r in rows])
        for pool in POOLS:
            for size in SIZES:
                row, best = best_timing(self.feb, pool, size)
                self.assertEqual(best, max(timing_pnl(r, self.feb["trade"], pool, size) for r in rows))
        self.assertEqual(HEADLINE, 1_000_000)
        self.assertEqual(HEADLINE_POOL, "USDT")
        self.assertGreater(headline(self.feb), 0)
        s = summary(self.feb)
        self.assertEqual(s["headline"], headline(self.feb))

    def test_spot_checks(self):
        for c in self.data["spot_checks"]:
            for pool in ("usdc", "usdt"):
                value, when = spot_low(c, pool)
                self.assertTrue(c["start_utc"] <= when <= c["end_utc"])
        lows = {c["name"]: min(spot_low(c, "usdc")[0], spot_low(c, "usdt")[0]) for c in self.data["spot_checks"]}
        self.assertGreater(lows["2025-06-26 Resupply exploit"], 0.99)
        self.assertGreater(lows["2025-12-05 CoinMarketCap all-time low"], 0.99)
        self.assertLess(lows["2026-10-29 USDC-pool dip"], 0.99)

    def test_rules(self):
        for _, rule in RULES:
            r = rule_stats(self.events, rule)
            self.assertLessEqual(r["followed"], r["fired"])
            self.assertLessEqual(r["fired"], r["readings"])

    def test_generated_exhibit(self):
        self.assertEqual(report(self.data), (ROOT / "docs/crvusd.md").read_text(encoding="utf-8"))

    def test_figures(self):
        s = summary(self.feb)
        self.assertEqual(round(s["headline"], 2), 10927.24)
        self.assertEqual(s["USDT"]["best"], 1738719)
        self.assertEqual(round(s["USDT"]["best_pnl"], 2), 12598.09)
        self.assertEqual(s["USDT"]["ceiling"], 3451025)
        self.assertEqual(s["USDC"]["best"], 1553333)
        self.assertEqual(round(s["USDC"]["best_pnl"], 2), 9277.92)
        self.assertEqual(s["USDC"]["ceiling"], 3101754)
        self.assertEqual(round(s["low"], 4), 0.9814)
        spots = {c["name"]: c for c in self.data["spot_checks"]}
        self.assertEqual(round(spot_low(spots["2026-10-29 USDC-pool dip"], "usdc")[0], 4), 0.9852)
        self.assertEqual(round(spot_low(spots["2025-06-26 Resupply exploit"], "usdt")[0], 4), 0.9989)
        self.assertEqual(round(spot_low(spots["2025-12-05 CoinMarketCap all-time low"], "usdt")[0], 4), 0.9993)
