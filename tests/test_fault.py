"""
LIFELINE Phase 2 - Fault-Injection Tests
Injects structural, topological, and numerical faults into valid CaseData
and verifies that the validation layer rejects every injected fault,
alongside verifying rejection of broken test workbooks in validator/tests/.

Authors: Irtaza Shahid (24I-0104) & Muhammad Harris (24I-0020) | Section AI-A | BS AI
"""

import copy
import os
import unittest

from src.data_loader import load_workbook
from src.validation import assert_valid_case, validate_case, ValidationError
from src.campaign import run_case


def _make_valid_minimal_case():
    return {
        "case_id": "66-00",
        "group_seed": 66,
        "case_no": 0,
        "tier": "S",
        "scenario": 1,
        "capacity": 10,
        "targets": [1, 2, 3],
        "edit_bound": 5,
        "tour_length": 40,
        "sensor_nodes": 4,
        "sensor_k": 1,
        "safety_vars": 3,
        "rations_target": 10,
        "crates": [
            {"crate_id": 1, "cat": 0, "weight": 5, "value": 20, "expiry": 100, "serial": "10000001"},
            {"crate_id": 2, "cat": 1, "weight": 6, "value": 25, "expiry": 100, "serial": "10000002"},
        ],
        "locations": [
            {"loc_id": 0, "type": "D", "penalty": 0},
            {"loc_id": 1, "type": "S", "penalty": 1},
            {"loc_id": 2, "type": "H", "penalty": 2},
            {"loc_id": 3, "type": "S", "penalty": 0},
        ],
        "roads": [
            {"road_no": 0, "u": 0, "v": 1, "minutes": 5, "cable": 3},
            {"road_no": 1, "u": 1, "v": 2, "minutes": 5, "cable": 4},
            {"road_no": 2, "u": 2, "v": 3, "minutes": 5, "cable": 5},
        ],
        "waves": {1: [0], 2: [2]},
        "radio_log": "AABBCC",
        "radio_patterns": [{"pattern_no": i, "pattern": "AA", "count": 1} for i in range(6)],
        "radio_reports": {"report_a": "AB", "report_b": "AC"},
        "windows": [{"window_id": 1, "start": 0, "finish": 30, "value": 10}],
        "incidents": [{"alarm_id": 1, "tick": 0, "priority": 5}],
        "sites": [
            {"site_no": 0, "x": 0, "y": 0},
            {"site_no": 1, "x": 10, "y": 0},
            {"site_no": 2, "x": 10, "y": 10},
            {"site_no": 3, "x": 0, "y": 10},
        ],
        "tour": [0, 1, 2, 3],
        "pipeline_dims": [10, 20, 30],
        "drum_prices": {1: 5, 2: 12},
        "sensor_edges": [(0, 1), (0, 2), (0, 3)],
        "sensor_cover": [0],
        "safety_rules": [{"rule_no": 1, "lit_1": 1, "lit_2": -2, "lit_3": 3}],
        "safety_planted": {1: 1, 2: 1, 3: 1},
        "rations": [{"item": 0, "value": 4, "planted": 1}, {"item": 1, "value": 6, "planted": 1}],
        "claims": None,
    }


class TestFaultInjection(unittest.TestCase):
    def setUp(self):
        self.base = _make_valid_minimal_case()
        self.assertTrue(assert_valid_case(self.base))

    def test_fault_negative_capacity(self):
        bad = copy.deepcopy(self.base)
        bad["capacity"] = 0
        with self.assertRaises(ValidationError):
            run_case(bad, profile_memory=False)

    def test_fault_negative_crate_weight(self):
        bad = copy.deepcopy(self.base)
        bad["crates"][0]["weight"] = -3
        ok, errs = validate_case(bad)
        self.assertFalse(ok)
        self.assertTrue(any("weight" in e for e in errs))

    def test_fault_disconnected_road_network(self):
        bad = copy.deepcopy(self.base)
        bad["roads"].pop()  # disconnect location 3
        with self.assertRaises(ValidationError):
            assert_valid_case(bad)

    def test_fault_overlapping_wave_closures(self):
        bad = copy.deepcopy(self.base)
        bad["waves"][2].append(0)  # road 0 in both wave 1 and wave 2
        with self.assertRaises(ValidationError):
            assert_valid_case(bad)

    def test_fault_hq_nonzero_penalty(self):
        bad = copy.deepcopy(self.base)
        bad["locations"][0]["penalty"] = 4
        with self.assertRaises(ValidationError):
            assert_valid_case(bad)

    def test_fault_invalid_safety_rule_duplicate_var(self):
        bad = copy.deepcopy(self.base)
        bad["safety_rules"][0] = {"rule_no": 1, "lit_1": 1, "lit_2": -1, "lit_3": 3}
        with self.assertRaises(ValidationError):
            assert_valid_case(bad)

    def test_fault_decreasing_incident_tick(self):
        bad = copy.deepcopy(self.base)
        bad["incidents"] = [
            {"alarm_id": 1, "tick": 5, "priority": 5},
            {"alarm_id": 2, "tick": 2, "priority": 8},
        ]
        with self.assertRaises(ValidationError):
            assert_valid_case(bad)

    def test_fault_missing_required_key(self):
        bad = copy.deepcopy(self.base)
        del bad["crates"]
        with self.assertRaises(ValidationError):
            assert_valid_case(bad)

    def test_broken_workbook_rejection_integration(self):
        """Ensure a broken workbook from validator/tests/ is rejected by our Phase 1/2 validator."""
        import sys
        sys.path.insert(0, os.path.abspath("validator"))
        from validator import Validator
        broken_file = os.path.join("validator", "tests", "case_00_broken_2_V2_crate_weight.xlsx")
        if os.path.exists(broken_file):
            v = Validator(broken_file)
            passed, errs = v.run_all()
            self.assertFalse(passed)
            self.assertGreater(len(errs), 0)


if __name__ == "__main__":
    unittest.main()
