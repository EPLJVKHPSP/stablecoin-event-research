import unittest

from research.chain import ROOT
from research import crvusd
from research.model import load
from research.pharos import excerpt, gap, load as load_pharos, report


class PharosTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_pharos()

    def test_daily_files(self):
        days = [d["date"] for d in self.data["daily"]]
        self.assertEqual(days, sorted(days))
        self.assertEqual(days[0], "2026-09-16")
        # No dated file was published during the stUSDS freeze.
        self.assertEqual(gap(self.data, "2026-11-08", "2026-12-04"), [])
        last = self.data["daily"][-1]["coins"]
        self.assertEqual(last["stusds-sky"]["safetyScore"], 63)
        self.assertIsNone(last["stusds-sky"]["dewsBand"])
        self.assertEqual(last["crvusd-curve"]["dewsBand"], "WATCH")

    def test_depeg_export_has_no_tracked_events(self):
        export = self.data["depeg_export"]
        self.assertEqual(export["events"], 43)
        self.assertTrue(all(rows == [] for rows in export["coins"].values()))

    def test_excerpts(self):
        self.assertIn("$17.4 million", excerpt(self.data, "stusds", "On November 30"))
        self.assertIn("1.19M USDC", excerpt(self.data, "crvusd", "26,521,651"))
        self.assertIn("$0.968", excerpt(self.data, "crvusd_case_study", "Resupply"))
        for page in self.data["pages"].values():
            self.assertEqual(page["missing"], [])

    def test_generated_exhibit(self):
        expected = (ROOT / "docs/pharos.md").read_text(encoding="utf-8")
        self.assertEqual(report(self.data, load(), crvusd.load()), expected)
