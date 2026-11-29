"""
LIFELINE Phase 2 - Integration Tests
Tests the end-to-end Campaign Coordinator pipeline: loading cases.xlsx,
validating inputs, running all 9 modules, and generating structured CSV records.

Authors: Irtaza Shahid (24I-0104) & Muhammad Harris (24I-0020) | Section AI-A | BS AI
"""

import csv
import os
import tempfile
import unittest

from src.campaign import run_campaign, write_results_csv, MODULES


class TestIntegrationPipeline(unittest.TestCase):
    def test_end_to_end_multi_tier_campaign(self):
        subset = ["66-00", "66-20", "66-40", "66-47", "66-48"]
        cases, all_results, records = run_campaign(
            input_path="cases.xlsx",
            profile_memory=True,
            case_filter=subset,
        )

        self.assertEqual(len(all_results), len(subset))
        self.assertEqual(len(records), len(subset) * len(MODULES))

        for cid in subset:
            self.assertIn(cid, all_results)
            mods = all_results[cid]["modules"]
            self.assertEqual(set(mods.keys()), {m[0] for m in MODULES})
            for m_code, m_res in mods.items():
                self.assertGreaterEqual(m_res["primary_time_ms"], 0.0)
                self.assertGreaterEqual(m_res["primary_mem_kb"], 0.0)

        # Verify Tier S claims flag on 66-00
        for claim_mod in ("A", "C", "G", "H", "I"):
            self.assertTrue(
                all_results["66-00"]["modules"][claim_mod]["meta"]["claim_ok"],
                f"66-00 claim check failed for module {claim_mod}",
            )

        # Verify CSV export
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "integration_results.csv")
            write_results_csv(records, csv_path)
            self.assertTrue(os.path.exists(csv_path))
            with open(csv_path, "r", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), len(subset) * 9)


if __name__ == "__main__":
    unittest.main()
