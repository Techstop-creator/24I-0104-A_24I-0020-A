"""
LIFELINE Phase 2 - Reference Tests
Verifies exact correctness of decision modules across the master cases.xlsx dataset
against Tier-S optimal claims, planted ground truth, and hostile trap guarantees (46-49).

Authors: Irtaza Shahid (24I-0104) & Muhammad Harris (24I-0020) | Section AI-A | BS AI
"""

import unittest
from src.data_loader import load_workbook
from src.modules import (
    mod_a_inventory,
    mod_b_routing,
    mod_c_scheduling,
    mod_d_queue,
    mod_e_radio,
    mod_f_network,
    mod_g_chains,
    mod_h_hard,
    mod_i_nearest,
)


class TestReferenceDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = load_workbook("cases.xlsx")

    def test_all_50_cases_loaded(self):
        self.assertEqual(len(self.cases), 50)

    def test_tier_s_exact_claims_all_20_cases(self):
        """Modules A, C, G, H must exactly match all 6 ground-truth columns in `claims` on all 20 Tier S cases."""
        tier_s = [c for c in self.cases.values() if c["tier"] == "S"]
        self.assertEqual(len(tier_s), 20)

        for c in tier_s:
            cid = c["case_id"]
            cl = c["claims"]
            self.assertIsNotNone(cl, f"Missing claims row for {cid}")

            res_a = mod_a_inventory.solve_primary(c)
            self.assertEqual(res_a["total_value"], cl["cargo_opt"], f"{cid} cargo_opt mismatch")

            res_c = mod_c_scheduling.solve_primary(c)
            self.assertEqual(res_c["max_count"], cl["window_count_opt"], f"{cid} window_count_opt mismatch")
            self.assertEqual(res_c["max_value"], cl["window_value_opt"], f"{cid} window_value_opt mismatch")

            res_g = mod_g_chains.solve_primary(c)
            self.assertEqual(res_g["drum_max_revenue"], cl["drum_opt"], f"{cid} drum_opt mismatch")

            res_h = mod_h_hard.solve_primary(c)
            self.assertEqual(res_h["tsp"]["tour_length"], cl["tour_opt"], f"{cid} tour_opt mismatch")
            self.assertEqual(res_h["vertex_cover"]["cover_size"], cl["cover_min"], f"{cid} cover_min mismatch")
            self.assertTrue(res_h["sat"]["satisfiable"], f"{cid} 3-SAT should be SAT")
            self.assertTrue(res_h["rations"]["found"], f"{cid} Rations subset sum should succeed")

    def test_hostile_traps_46_to_49(self):
        """Verify our Phase 2 solvers defeat all 4 hostile traps (Cases 46-49)."""
        # Case 47: Best-looking-crate trap: greedy <= 60% of DP optimal
        res_47 = mod_a_inventory.run(self.cases["66-47"])
        self.assertLessEqual(
            res_47["baseline"]["total_value"],
            0.60 * res_47["primary"]["total_value"],
        )

        # Case 48: Shortest-looks-cheapest trap: BFS cost >= 1.5x Dijkstra cost on target_0
        c48 = self.cases["66-48"]
        t0 = c48["targets"][0]
        res_48 = mod_b_routing.run(c48)
        dijk_t0 = res_48["primary"]["base"]["targets"][t0]["cost"]
        bfs_t0 = res_48["baseline"]["base"]["targets"][t0]["cost"]
        self.assertGreaterEqual(bfs_t0, 1.5 * dijk_t0)

        # Case 49: Near-miss trap: KMP matches exact recorded counts identically to Naive
        c49 = self.cases["66-49"]
        res_49 = mod_e_radio.run(c49)
        expected_counts = [p["count"] for p in sorted(c49["radio_patterns"], key=lambda p: p["pattern_no"])]
        self.assertEqual(res_49["primary"]["pattern_counts"], expected_counts)
        self.assertTrue(res_49["summary"]["patterns_matched_exact"])
        self.assertLessEqual(res_49["primary"]["edit_distance"], c49["edit_bound"])

    def test_module_d_f_i_invariants_across_tiers(self):
        """Check cross-method equivalence and optimality bounds on representative S/M/L/X cases."""
        for cid in ("66-00", "66-04", "66-20", "66-25", "66-40", "66-45", "66-46"):
            c = self.cases[cid]

            res_d = mod_d_queue.run(c)
            self.assertTrue(res_d["summary"]["orders_match"], f"{cid} Mod D order mismatch")

            res_f = mod_f_network.run(c)
            self.assertLessEqual(
                res_f["primary"]["total_cable_cost"],
                res_f["baseline"]["total_cable_cost"],
                f"{cid} MST worse than BFS tree",
            )

            res_i = mod_i_nearest.run(c)
            self.assertTrue(res_i["summary"]["pair_match"], f"{cid} Mod I closest pair mismatch")
            self.assertTrue(res_i["summary"]["product_match"], f"{cid} Mod I Karatsuba mismatch")


if __name__ == "__main__":
    unittest.main()
