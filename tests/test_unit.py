"""
LIFELINE Phase 2 - Unit Tests
Tests all 9 decision modules (A-I) on handcrafted deterministic unit cases and edge cases.

Authors: Irtaza Shahid (24I-0104) & Muhammad Harris (24I-0020) | Section AI-A | BS AI
"""

import unittest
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


class TestModuleUnit(unittest.TestCase):
    def test_module_a_knapsack_vs_greedy_trap(self):
        # Classic ratio trap: item 1 has best ratio 5.0 (w=11, v=55),
        # items 2, 3 have ratio 4.8 (w=10, v=48 each). W=20 => DP=96, Greedy=55.
        case = {
            "capacity": 20,
            "crates": [
                {"crate_id": 1, "weight": 11, "value": 55},
                {"crate_id": 2, "weight": 10, "value": 48},
                {"crate_id": 3, "weight": 10, "value": 48},
            ],
        }
        res = mod_a_inventory.run(case)
        self.assertEqual(res["primary"]["total_value"], 96)
        self.assertEqual(res["primary"]["selected_ids"], [2, 3])
        self.assertEqual(res["baseline"]["total_value"], 55)
        self.assertFalse(res["summary"]["baseline_optimal"])

    def test_module_a_empty_case(self):
        res = mod_a_inventory.solve_primary({"capacity": 0, "crates": []})
        self.assertEqual(res["total_value"], 0)
        self.assertEqual(res["selected_ids"], [])

    def test_module_b_dijkstra_vs_bfs_and_waves(self):
        # 0 -> 1 direct (min=60, pen[1]=6 => cost 66, 1 hop)
        # 0 -> 2 -> 3 -> 1 detour (min=1 each, pen=0,0,6 => cost 9, 3 hops)
        case = {
            "locations": [
                {"loc_id": 0, "type": "D", "penalty": 0},
                {"loc_id": 1, "type": "S", "penalty": 6},
                {"loc_id": 2, "type": "J", "penalty": 0},
                {"loc_id": 3, "type": "J", "penalty": 0},
            ],
            "roads": [
                {"road_no": 0, "u": 0, "v": 1, "minutes": 60, "cable": 10},
                {"road_no": 1, "u": 0, "v": 2, "minutes": 1, "cable": 2},
                {"road_no": 2, "u": 2, "v": 3, "minutes": 1, "cable": 2},
                {"road_no": 3, "u": 3, "v": 1, "minutes": 1, "cable": 2},
            ],
            "waves": {1: [1]},  # Wave 1 cuts detour edge 1, forcing direct path
            "targets": [1],
        }
        res = mod_b_routing.run(case)
        self.assertEqual(res["primary"]["base"]["targets"][1]["cost"], 9)
        self.assertEqual(res["baseline"]["base"]["targets"][1]["cost"], 66)
        self.assertEqual(res["primary"]["after_waves"][1]["targets"][1]["cost"], 66)

    def test_module_c_touching_intervals_weighted_vs_eft(self):
        # Two touching intervals [0,5] (v=2) and [5,10] (v=2) vs single [1,9] (v=10)
        case = {
            "windows": [
                {"window_id": 1, "start": 0, "finish": 5, "value": 2},
                {"window_id": 2, "start": 5, "finish": 10, "value": 2},
                {"window_id": 3, "start": 1, "finish": 9, "value": 10},
            ]
        }
        res = mod_c_scheduling.run(case)
        self.assertEqual(res["primary"]["max_value"], 10)
        self.assertEqual(res["primary"]["max_count"], 2)
        self.assertEqual(res["baseline"]["count"], 2)
        self.assertEqual(res["baseline"]["total_value"], 4)

    def test_module_d_priority_queue_tiebreak_and_parity(self):
        case = {
            "incidents": [
                {"alarm_id": 1, "tick": 0, "priority": 3},
                {"alarm_id": 2, "tick": 0, "priority": 9},
                {"alarm_id": 3, "tick": 1, "priority": 9},
                {"alarm_id": 4, "tick": 5, "priority": 5},
            ]
        }
        res = mod_d_queue.run(case)
        self.assertTrue(res["summary"]["orders_match"])
        self.assertEqual(res["primary"]["released_count"], 4)
        # First released at t=0 must be alarm_id=2 (prio 9), then alarm_id=3 (prio 9 at t=1)
        self.assertEqual(res["primary"]["first_10"][0][1], 2)
        self.assertEqual(res["primary"]["first_10"][1][1], 3)

    def test_module_e_kmp_overlaps_edit_script_and_huffman(self):
        case = {
            "radio_log": "AAAAAA",
            "radio_patterns": [
                {"pattern_no": 0, "pattern": "AA", "count": 5},
                {"pattern_no": 1, "pattern": "AAAA", "count": 3},
                {"pattern_no": 2, "pattern": "AB", "count": 0},
            ],
            "radio_reports": {"report_a": "KITTEN", "report_b": "SITTING"},
            "edit_bound": 5,
        }
        res = mod_e_radio.run(case)
        self.assertEqual(res["primary"]["pattern_counts"], [5, 3, 0])
        self.assertTrue(res["summary"]["patterns_matched_exact"])
        self.assertEqual(res["primary"]["edit_distance"], 3)
        # Single symbol alphabet Huffman encodes at 1 bit/char
        self.assertEqual(res["primary"]["huffman_bits"], 6)
        self.assertEqual(res["baseline"]["fixed_6bit_total"], 36)

    def test_module_f_kruskal_vs_bfs_tree(self):
        case = {
            "locations": [
                {"loc_id": 0, "type": "D", "penalty": 0},
                {"loc_id": 1, "type": "S", "penalty": 0},
                {"loc_id": 2, "type": "H", "penalty": 0},
            ],
            "roads": [
                {"road_no": 0, "u": 0, "v": 1, "minutes": 5, "cable": 100},
                {"road_no": 1, "u": 0, "v": 2, "minutes": 5, "cable": 1},
                {"road_no": 2, "u": 1, "v": 2, "minutes": 5, "cable": 2},
            ],
            "waves": {1: [1]},
        }
        res = mod_f_network.run(case)
        self.assertEqual(res["primary"]["total_cable_cost"], 3)
        self.assertEqual(res["baseline"]["total_cable_cost"], 101)

    def test_module_g_matrix_chain_and_drum_cutting(self):
        # Matrix dims 10x30, 30x5, 5x60 => ((M1*M2)*M3) = 10*30*5 + 10*5*60 = 4500
        # Drum prices: len 1->1, len 2->5, len 3->8, len 4->9 => opt for L=4 is 2+2 = 10
        case = {
            "pipeline_dims": [10, 30, 5, 60],
            "drum_prices": {1: 1, 2: 5, 3: 8, 4: 9},
        }
        res = mod_g_chains.run(case)
        self.assertEqual(res["primary"]["matrix_min_ops"], 4500)
        self.assertEqual(res["primary"]["drum_max_revenue"], 10)

    def test_module_h_sat_unsat_rations_tsp_vc(self):
        # Unsatisfiable 2-clause contradictions in 3-SAT vs valid case
        sat_case = {
            "case_id": "UNIT-00",
            "safety_vars": 3,
            "safety_rules": [
                {"rule_no": 1, "lit_1": 1, "lit_2": 2, "lit_3": 3},
                {"rule_no": 2, "lit_1": -1, "lit_2": -2, "lit_3": 3},
            ],
            "rations": [
                {"item": 0, "value": 6},
                {"item": 1, "value": 5},
                {"item": 2, "value": 5},
            ],
            "rations_target": 10,  # Greedy picks 6 and misses 5+5=10!
            "sites": [
                {"site_no": 0, "x": 0, "y": 0},
                {"site_no": 1, "x": 0, "y": 10},
                {"site_no": 2, "x": 10, "y": 10},
                {"site_no": 3, "x": 10, "y": 0},
            ],
            "sensor_nodes": 4,
            "sensor_edges": [(0, 1), (0, 2), (0, 3)],  # Star centered at 0 => cover_min = 1
        }
        prim = mod_h_hard.solve_primary(sat_case)
        base = mod_h_hard.solve_baseline(sat_case)
        self.assertTrue(prim["sat"]["satisfiable"])
        self.assertTrue(prim["rations"]["found"])
        self.assertFalse(base["rations"]["found"])
        self.assertEqual(prim["tsp"]["tour_length"], 40)
        self.assertEqual(prim["vertex_cover"]["cover_size"], 1)

    def test_module_i_closest_pair_and_karatsuba(self):
        # Test exact agreement on 50-digit serial products and strip-spanning closest pair
        case = {
            "sites": [
                {"site_no": 0, "x": 0, "y": 0},
                {"site_no": 1, "x": 4, "y": 0},
                {"site_no": 2, "x": 5, "y": 1},  # Closest to 1: sq_dist = 1+1 = 2 across split
                {"site_no": 3, "x": 10, "y": 10},
                {"site_no": 4, "x": 20, "y": 20},
            ],
            "crates": [
                {"crate_id": i, "serial": str(10000000 + i * 1234567)}
                for i in range(1, 17)
            ],
        }
        res = mod_i_nearest.run(case)
        self.assertEqual(res["primary"]["min_sq_dist"], 2)
        self.assertEqual(res["primary"]["closest_pair"], (1, 2))
        self.assertTrue(res["summary"]["pair_match"])
        self.assertTrue(res["summary"]["product_match"])
        # Verify against Python arbitrary-precision int multiply directly
        num_a = "".join(str(c["serial"]) for c in case["crates"][:8])
        num_b = "".join(str(c["serial"]) for c in case["crates"][8:])
        self.assertEqual(res["primary"]["product_str"], str(int(num_a) * int(num_b)))


if __name__ == "__main__":
    unittest.main()
