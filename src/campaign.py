"""
LIFELINE Campaign Coordinator (Phase 2)
Orchestrates data loading, validation, execution of all 9 decision modules (A-I),
unperturbed timing benchmarks, tracemalloc memory profiling, Tier-S claim verification,
and output generation for all 50 LIFELINE scenarios.

Author: Irtaza Shahid (24I-0104) | Section AI-A | BS Artificial Intelligence
Course: Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)
"""

import argparse
import csv
import os
import time
import tracemalloc

from src.data_loader import load_workbook
from src.validation import assert_valid_case, ValidationError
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

SCENARIO_NAMES = {
    1: "Delta Flood",
    2: "Mountain Earthquake",
    3: "Coastal Cyclone",
    4: "Urban Flash Flood",
    5: "Landslide Corridor",
    6: "Outbreak Camp",
}

MODULES = [
    ("A", "Relief Inventory", mod_a_inventory),
    ("B", "Route Planning", mod_b_routing),
    ("C", "Rescue Scheduling", mod_c_scheduling),
    ("D", "Emergency Queue", mod_d_queue),
    ("E", "Radio Logs", mod_e_radio),
    ("F", "Network Planning", mod_f_network),
    ("G", "Chains & Cuts", mod_g_chains),
    ("H", "Hard Planning", mod_h_hard),
    ("I", "Nearest & Checksums", mod_i_nearest),
]


def _measure_timed(fn, case_data):
    """Run solver cleanly without tracemalloc distortion and return (result, elapsed_ms)."""
    t0 = time.perf_counter()
    res = fn(case_data)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return res, elapsed_ms


def _measure_memory(fn, case_data):
    """Run solver under tracemalloc and return peak memory allocation in KiB."""
    tracemalloc.start()
    try:
        fn(case_data)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak / 1024.0


def _extract_module_metrics(mod_code, primary, baseline, case_data):
    """Extract uniform primary_metric, baseline_metric, quality_gap, and claim_match flags."""
    if mod_code == "A":
        p_val = primary["total_value"]
        b_val = baseline["total_value"]
        gap = round((1.0 - b_val / p_val) * 100.0, 2) if p_val > 0 else 0.0
        claim = case_data["claims"]["cargo_opt"] if case_data.get("claims") else None
        claim_ok = (p_val == claim) if claim is not None else None
        return {
            "primary_score": p_val,
            "baseline_score": b_val,
            "metric_label": "value",
            "advantage": f"baseline_gap={gap}%",
            "claim_ok": claim_ok,
            "detail": f"cap={primary['capacity']} wt={primary['total_weight']}/{baseline['total_weight']} crates={len(primary['selected_ids'])}",
        }

    if mod_code == "B":
        p_cost = primary["base"]["sum_target_cost"]
        b_cost = baseline["base"]["sum_target_cost"]
        ratio = round(b_cost / p_cost, 3) if (p_cost and b_cost is not None) else None
        any_cut = any(bool(w["disconnected_targets"]) for w in primary["after_waves"].values())
        return {
            "primary_score": p_cost if p_cost is not None else -1,
            "baseline_score": b_cost if b_cost is not None else -1,
            "metric_label": "target_cost_sum",
            "advantage": f"bfs_ratio={ratio}x",
            "claim_ok": None,
            "detail": f"reach={primary['base']['reachable_count']}->{primary['final_reachable_count']} cut={any_cut}",
        }

    if mod_code == "C":
        p_val = primary["max_value"]
        b_val = baseline["total_value"]
        gain = round(((p_val - b_val) / b_val) * 100.0, 2) if b_val > 0 else 0.0
        claim_ok = None
        if case_data.get("claims"):
            cl = case_data["claims"]
            claim_ok = (p_val == cl["window_value_opt"]) and (primary["max_count"] == cl["window_count_opt"])
        return {
            "primary_score": p_val,
            "baseline_score": b_val,
            "metric_label": "window_value",
            "advantage": f"dp_gain=+{gain}%",
            "claim_ok": claim_ok,
            "detail": f"dp_cnt={primary['count']} max_cnt={primary['max_count']} eft_cnt={baseline['count']}",
        }

    if mod_code == "D":
        return {
            "primary_score": primary["weighted_wait"],
            "baseline_score": baseline["weighted_wait"],
            "metric_label": "weighted_wait",
            "advantage": f"checksum_match={primary['order_checksum'] == baseline['order_checksum']}",
            "claim_ok": None,
            "detail": f"released={primary['released_count']} max_wait={primary['max_wait_ticks']} last_t={primary['last_tick']}",
        }

    if mod_code == "E":
        huff = primary["huffman_bits"]
        fixed = baseline["fixed_6bit_total"]
        savings = round(((fixed - huff) / fixed) * 100.0, 2) if fixed > 0 else 0.0
        pat_ok = primary["pattern_counts"] == baseline["pattern_counts"]
        ed_ok = primary["edit_distance"] <= case_data["edit_bound"]
        return {
            "primary_score": huff,
            "baseline_score": fixed,
            "metric_label": "encoded_bits",
            "advantage": f"huff_save={savings}%",
            "claim_ok": pat_ok and ed_ok,
            "detail": f"matches={primary['total_matches']} ed={primary['edit_distance']}<={case_data['edit_bound']} (greedy={baseline['greedy_edit_dist']})",
        }

    if mod_code == "F":
        p_c = primary["total_cable_cost"]
        b_c = baseline["total_cable_cost"]
        sav = round(((b_c - p_c) / b_c) * 100.0, 2) if b_c > 0 else 0.0
        return {
            "primary_score": p_c,
            "baseline_score": b_c,
            "metric_label": "cable_cost",
            "advantage": f"mst_save={sav}%",
            "claim_ok": None,
            "detail": f"edges={primary['edges_count']} post_wave_comp={primary['post_wave_components']}",
        }

    if mod_code == "G":
        p_m = primary["matrix_min_ops"]
        b_m = baseline["matrix_seq_ops"]
        msav = round(((b_m - p_m) / b_m) * 100.0, 2) if b_m > 0 else 0.0
        p_d = primary["drum_max_revenue"]
        b_d = baseline["drum_greedy_revenue"]
        claim = case_data["claims"]["drum_opt"] if case_data.get("claims") else None
        claim_ok = (p_d == claim) if claim is not None else None
        return {
            "primary_score": p_m,
            "baseline_score": b_m,
            "metric_label": "matrix_ops",
            "advantage": f"mat_save={msav}% drum={p_d}/{b_d}",
            "claim_ok": claim_ok,
            "detail": f"drum_dp={p_d} drum_greedy={b_d}",
        }

    if mod_code == "H":
        p_tsp = primary["tsp"]["tour_length"]
        b_tsp = baseline["tsp"]["tour_length"]
        p_vc = primary["vertex_cover"]["cover_size"]
        b_vc = baseline["vertex_cover"]["cover_size"]
        p_sat = primary["sat"]["satisfiable"]
        b_sat = baseline["sat"]["satisfiable"]
        p_rat = primary["rations"]["found"]
        b_rat = baseline["rations"]["found"]
        claim_ok = None
        if case_data.get("claims"):
            cl = case_data["claims"]
            claim_ok = (p_tsp == cl["tour_opt"]) and (p_vc == cl["cover_min"]) and p_sat and p_rat
        return {
            "primary_score": p_tsp + p_vc,
            "baseline_score": b_tsp + b_vc,
            "metric_label": "tsp_plus_vc",
            "advantage": f"sat={p_sat}/{b_sat} rat={p_rat}/{b_rat} tsp={p_tsp}/{b_tsp} vc={p_vc}/{b_vc}",
            "claim_ok": claim_ok,
            "detail": f"tsp_method={primary['tsp']['method']} vc_method={primary['vertex_cover']['method']}",
        }

    if mod_code == "I":
        pair_ok = (
            primary["min_sq_dist"] == baseline["min_sq_dist"]
            and primary["closest_pair"] == baseline["closest_pair"]
        )
        prod_ok = primary["product_str"] == baseline["product_str"]
        return {
            "primary_score": primary["min_sq_dist"],
            "baseline_score": baseline["min_sq_dist"],
            "metric_label": "min_sq_dist",
            "advantage": f"exact_match={pair_ok and prod_ok}",
            "claim_ok": pair_ok and prod_ok,
            "detail": f"pair={primary['closest_pair']} prod_digits={primary['product_digits']}",
        }

    raise ValueError(f"Unknown module code: {mod_code}")


def run_case(case_data, profile_memory=True, include_baseline=True):
    """Validate and run all 9 decision modules on a single case."""
    assert_valid_case(case_data)
    cid = case_data["case_id"]
    case_results = {}
    records = []

    for mod_code, mod_name, mod in MODULES:
        primary_res, prim_ms = _measure_timed(mod.solve_primary, case_data)
        prim_kb = _measure_memory(mod.solve_primary, case_data) if profile_memory else 0.0

        if include_baseline:
            base_res, base_ms = _measure_timed(mod.solve_baseline, case_data)
            base_kb = _measure_memory(mod.solve_baseline, case_data) if profile_memory else 0.0
        else:
            base_res, base_ms, base_kb = {}, 0.0, 0.0

        meta = _extract_module_metrics(mod_code, primary_res, base_res, case_data)

        case_results[mod_code] = {
            "module_code": mod_code,
            "module_name": mod_name,
            "primary": primary_res,
            "baseline": base_res,
            "primary_time_ms": round(prim_ms, 4),
            "baseline_time_ms": round(base_ms, 4),
            "primary_mem_kb": round(prim_kb, 2),
            "baseline_mem_kb": round(base_kb, 2),
            "meta": meta,
        }

        records.append({
            "case_id": cid,
            "case_no": case_data["case_no"],
            "tier": case_data["tier"],
            "scenario": case_data["scenario"],
            "scenario_name": SCENARIO_NAMES.get(case_data["scenario"], "Unknown"),
            "module": mod_code,
            "module_name": mod_name,
            "primary_time_ms": round(prim_ms, 4),
            "baseline_time_ms": round(base_ms, 4),
            "speedup": round(base_ms / prim_ms, 3) if prim_ms > 0 else 0.0,
            "primary_mem_kb": round(prim_kb, 2),
            "baseline_mem_kb": round(base_kb, 2),
            "primary_score": meta["primary_score"],
            "baseline_score": meta["baseline_score"],
            "metric_label": meta["metric_label"],
            "advantage": meta["advantage"],
            "claim_ok": meta["claim_ok"],
            "detail": meta["detail"],
        })

    return case_results, records


def run_campaign(input_path="cases.xlsx", profile_memory=True, case_filter=None):
    """Run the complete LIFELINE campaign across all loaded cases."""
    cases = load_workbook(input_path)
    all_case_results = {}
    all_records = []

    ordered_ids = sorted(cases.keys(), key=lambda c: int(c.split("-")[1]))
    if case_filter is not None:
        filter_set = set(case_filter)
        ordered_ids = [cid for cid in ordered_ids if cid in filter_set]

    for cid in ordered_ids:
        cdata = cases[cid]
        c_res, c_recs = run_case(cdata, profile_memory=profile_memory)
        all_case_results[cid] = {
            "meta": {
                "case_id": cid,
                "case_no": cdata["case_no"],
                "tier": cdata["tier"],
                "scenario": cdata["scenario"],
                "scenario_name": SCENARIO_NAMES.get(cdata["scenario"], "Unknown"),
                "claims": cdata.get("claims"),
            },
            "modules": c_res,
        }
        all_records.extend(c_recs)

    return cases, all_case_results, all_records


def write_results_csv(records, output_path="results/results.csv"):
    """Write benchmark and comparison records to CSV."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    if not records:
        return
    fieldnames = list(records[0].keys())
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser(description="LIFELINE Phase 2 Relief-Command Engine")
    parser.add_argument("--input", type=str, default="cases.xlsx", help="Input workbook path")
    parser.add_argument("--out-csv", type=str, default="results/results.csv", help="Output CSV path")
    parser.add_argument("--no-mem", action="store_true", help="Disable tracemalloc memory profiling")
    parser.add_argument("--cases", nargs="*", default=None, help="Optional subset of case_ids (e.g. 66-00 66-47)")
    args = parser.parse_args()

    t0 = time.perf_counter()
    print(f"Loading and validating {args.input}...")
    _, all_results, records = run_campaign(
        input_path=args.input,
        profile_memory=not args.no_mem,
        case_filter=args.cases,
    )
    write_results_csv(records, args.out_csv)
    elapsed = time.perf_counter() - t0
    print(f"Campaign complete: {len(all_results)} cases x 9 modules = {len(records)} runs in {elapsed:.2f}s.")
    print(f"Saved results to {args.out_csv}")


if __name__ == "__main__":
    main()
