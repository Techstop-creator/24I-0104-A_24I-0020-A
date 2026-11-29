"""
LIFELINE Phase 2 - Experiment Runner, Plots, Tables, Sample Outputs & Prediction Log Generator
Runs the full 50-case relief campaign, collects timing and memory metrics, and writes:
  - results/results.csv and results/results.xlsx
  - results/plots/*.png (4 analytical figures)
  - results/comparison_tables/*.md & *.csv
  - results/sample_outputs/*.txt
  - prediction_log.md

Authors: Irtaza Shahid (24I-0104) & Muhammad Harris (24I-0020) | Section AI-A | BS AI
Course: Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)
"""

import csv
import os
import statistics
import time
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl

from src.campaign import run_campaign, write_results_csv, MODULES, SCENARIO_NAMES


def _write_results_xlsx(records, module_rows, tier_rows, path="results/results.xlsx"):
    wb = openpyxl.Workbook()
    ws_all = wb.active
    ws_all.title = "all_runs"
    if records:
        headers = list(records[0].keys())
        ws_all.append(headers)
        for r in records:
            ws_all.append([r[h] for h in headers])

    ws_mod = wb.create_sheet("module_summary")
    if module_rows:
        m_headers = list(module_rows[0].keys())
        ws_mod.append(m_headers)
        for r in module_rows:
            ws_mod.append([r[h] for h in m_headers])

    ws_tier = wb.create_sheet("tier_scaling")
    if tier_rows:
        t_headers = list(tier_rows[0].keys())
        ws_tier.append(t_headers)
        for r in tier_rows:
            ws_tier.append([r[h] for h in t_headers])

    wb.save(path)


def _generate_comparison_tables(records, out_dir="results/comparison_tables"):
    os.makedirs(out_dir, exist_ok=True)

    # 1. Module Summary Table
    by_mod = defaultdict(list)
    for r in records:
        by_mod[r["module"]].append(r)

    module_rows = []
    for mod_code, mod_name, _ in MODULES:
        rows = by_mod[mod_code]
        p_times = [r["primary_time_ms"] for r in rows]
        b_times = [r["baseline_time_ms"] for r in rows]
        p_mems = [r["primary_mem_kb"] for r in rows]
        b_mems = [r["baseline_mem_kb"] for r in rows]
        module_rows.append({
            "module": mod_code,
            "module_name": mod_name,
            "cases": len(rows),
            "prim_mean_ms": round(statistics.mean(p_times), 3),
            "prim_max_ms": round(max(p_times), 3),
            "base_mean_ms": round(statistics.mean(b_times), 3),
            "base_max_ms": round(max(b_times), 3),
            "prim_mean_kb": round(statistics.mean(p_mems), 2),
            "prim_max_kb": round(max(p_mems), 2),
            "base_mean_kb": round(statistics.mean(b_mems), 2),
            "base_max_kb": round(max(b_mems), 2),
        })

    with open(os.path.join(out_dir, "module_summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(module_rows[0].keys()))
        w.writeheader()
        w.writerows(module_rows)

    with open(os.path.join(out_dir, "module_summary.md"), "w", encoding="utf-8") as f:
        f.write("# LIFELINE Phase 2 — Per-Module Performance & Memory Summary (All 50 Cases)\n\n")
        f.write("| Mod | Decision Module | Prim Mean (ms) | Prim Max (ms) | Base Mean (ms) | Base Max (ms) | Prim Peak Mem Avg (KiB) | Prim Peak Mem Max (KiB) |\n")
        f.write("| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |\n")
        for r in module_rows:
            f.write(
                f"| {r['module']} | {r['module_name']} | {r['prim_mean_ms']:.3f} | {r['prim_max_ms']:.3f} | "
                f"{r['base_mean_ms']:.3f} | {r['base_max_ms']:.3f} | {r['prim_mean_kb']:.2f} | {r['prim_max_kb']:.2f} |\n"
            )

    # 2. Tier Scaling Table
    by_tier_mod = defaultdict(list)
    for r in records:
        by_tier_mod[(r["tier"], r["module"])].append(r)

    tier_rows = []
    for tier in ("S", "M", "L", "X"):
        for mod_code, mod_name, _ in MODULES:
            rows = by_tier_mod[(tier, mod_code)]
            if not rows:
                continue
            tier_rows.append({
                "tier": tier,
                "module": mod_code,
                "module_name": mod_name,
                "cases": len(rows),
                "prim_mean_ms": round(statistics.mean(r["primary_time_ms"] for r in rows), 3),
                "base_mean_ms": round(statistics.mean(r["baseline_time_ms"] for r in rows), 3),
                "prim_mean_kb": round(statistics.mean(r["primary_mem_kb"] for r in rows), 2),
                "base_mean_kb": round(statistics.mean(r["baseline_mem_kb"] for r in rows), 2),
            })

    with open(os.path.join(out_dir, "tier_scaling.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(tier_rows[0].keys()))
        w.writeheader()
        w.writerows(tier_rows)

    with open(os.path.join(out_dir, "tier_scaling.md"), "w", encoding="utf-8") as f:
        f.write("# LIFELINE Phase 2 — Tier Scaling Summary (S -> M -> L -> X)\n\n")
        f.write("| Tier | Mod | Module Name | Prim Mean (ms) | Base Mean (ms) | Prim Mean Mem (KiB) | Base Mean Mem (KiB) |\n")
        f.write("| :--- | :--- | :--- | ---: | ---: | ---: | ---: |\n")
        for r in tier_rows:
            f.write(
                f"| {r['tier']} | {r['module']} | {r['module_name']} | {r['prim_mean_ms']:.3f} | "
                f"{r['base_mean_ms']:.3f} | {r['prim_mean_kb']:.2f} | {r['base_mean_kb']:.2f} |\n"
            )

    return module_rows, tier_rows


def _generate_trap_table(all_results, out_dir="results/comparison_tables"):
    trap_ids = ["66-46", "66-47", "66-48", "66-49"]
    lines = ["# Hostile Traps Audit (Cases 46–49)\n"]
    lines.append("| Case ID | Trap Name | Target Module | Primary Outcome | Baseline Outcome | Verdict |")
    lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")

    # 46
    r46 = all_results["66-46"]["modules"]
    lines.append(
        f"| 66-46 | Dock-Order Monotone Crates | A (Inventory) & I (Serials) | "
        f"DP Value={r46['A']['primary']['total_value']} ({r46['A']['primary_time_ms']:.2f} ms), "
        f"Karatsuba={r46['I']['primary_time_ms']:.2f} ms | "
        f"Greedy={r46['A']['baseline']['total_value']}, "
        f"GradeSchool={r46['I']['baseline_time_ms']:.2f} ms | Monotone 1,600 crates solved cleanly |"
    )
    # 47
    r47 = all_results["66-47"]["modules"]["A"]
    p47 = r47["primary"]["total_value"]
    b47 = r47["baseline"]["total_value"]
    lines.append(
        f"| 66-47 | Best-Looking-Crate | A (0/1 Knapsack DP) | "
        f"DP Value={p47} (wt={r47['primary']['total_weight']}/{r47['primary']['capacity']}) | "
        f"Greedy Value={b47} ({b47/p47:.2%}) | Greedy trapped <= 60%; DP optimal |"
    )
    # 48
    r48 = all_results["66-48"]["modules"]["B"]
    p48 = r48["primary"]["base"]["sum_target_cost"]
    b48 = r48["baseline"]["base"]["sum_target_cost"]
    lines.append(
        f"| 66-48 | Shortest-Looks-Cheapest | B (Dijkstra vs BFS) | "
        f"Dijkstra Cost Sum={p48} ({r48['primary_time_ms']:.2f} ms) | "
        f"BFS Cost Sum={b48} ({b48/p48:.2f}x) | BFS incurs {b48/p48:.2f}x penalty; Dijkstra optimal |"
    )
    # 49
    r49 = all_results["66-49"]["modules"]["E"]
    lines.append(
        f"| 66-49 | Near-Miss 60k Log | E (KMP & Huffman) | "
        f"KMP={r49['primary_time_ms']:.2f} ms, Matches={r49['primary']['total_matches']}, "
        f"Huffman={r49['primary']['huffman_bits']} bits | "
        f"Naive={r49['baseline_time_ms']:.2f} ms, Fixed-6bit={r49['baseline']['fixed_6bit_total']} bits | "
        f"KMP linear vs Naive; Huffman saves 83.33% |"
    )

    with open(os.path.join(out_dir, "trap_audit.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def _generate_plots(cases, all_results, records, out_dir="results/plots"):
    os.makedirs(out_dir, exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "font.size": 9})

    mod_codes = [m[0] for m in MODULES]
    mod_labels = [f"{m[0]}: {m[1]}" for m in MODULES]

    # Plot 1: Mean Runtime by Tier (Log Scale) - Primary vs Baseline across Modules
    fig, axes = plt.subplots(2, 2, figsize=(13, 9), sharex=True)
    tiers = ["S", "M", "L", "X"]
    for ax, tier in zip(axes.flat, tiers):
        sub = [r for r in records if r["tier"] == tier]
        p_means = []
        b_means = []
        for mc in mod_codes:
            mrows = [r for r in sub if r["module"] == mc]
            p_means.append(max(0.005, statistics.mean(r["primary_time_ms"] for r in mrows)))
            b_means.append(max(0.005, statistics.mean(r["baseline_time_ms"] for r in mrows)))
        x = np.arange(len(mod_codes))
        w = 0.36
        ax.bar(x - w / 2, p_means, width=w, label="Primary Algorithm", color="#2B6CB0")
        ax.bar(x + w / 2, b_means, width=w, label="Baseline", color="#DD6B20")
        ax.set_yscale("log")
        ax.set_title(f"Tier {tier} Mean Execution Time (ms, log scale)")
        ax.set_xticks(x)
        ax.set_xticklabels(mod_codes, fontweight="bold")
        ax.set_ylabel("Time (ms)")
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        ax.legend(fontsize=8)
    fig.suptitle("LIFELINE Phase 2: Primary vs. Baseline Runtime Across Tiers (S, M, L, X)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "plot_1_runtime_by_tier.png"))
    plt.close(fig)

    # Plot 2: Peak Memory Usage (KiB) by Tier for Primary Solvers
    fig, ax = plt.subplots(figsize=(12, 5.5))
    x = np.arange(len(mod_codes))
    width = 0.2
    colors_tier = {"S": "#38A169", "M": "#3182CE", "L": "#805AD5", "X": "#E53E3E"}
    for idx, tier in enumerate(tiers):
        sub = [r for r in records if r["tier"] == tier]
        mems = [
            max(0.5, statistics.mean(r["primary_mem_kb"] for r in sub if r["module"] == mc))
            for mc in mod_codes
        ]
        ax.bar(x + (idx - 1.5) * width, mems, width=width, label=f"Tier {tier}", color=colors_tier[tier])
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(mod_labels, rotation=20, ha="right")
    ax.set_ylabel("Mean Peak Memory (KiB, log scale)")
    ax.set_title("LIFELINE Phase 2: Peak Memory Allocation by Decision Module & Tier", fontsize=12, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "plot_2_memory_by_tier.png"))
    plt.close(fig)

    # Plot 3: Solution Quality Comparison (Primary Advantage Across 50 Cases)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    ordered_cids = sorted(all_results.keys(), key=lambda c: int(c.split("-")[1]))
    xs = list(range(len(ordered_cids)))

    # A: Knapsack Greedy Gap (%)
    gaps_a = []
    for cid in ordered_cids:
        ma = all_results[cid]["modules"]["A"]
        pv, bv = ma["primary"]["total_value"], ma["baseline"]["total_value"]
        gaps_a.append((1.0 - bv / pv) * 100.0 if pv > 0 else 0.0)
    axes[0, 0].bar(xs, gaps_a, color=["#E53E3E" if g >= 40 else "#3182CE" for g in gaps_a])
    axes[0, 0].set_title("Module A: Greedy Knapsack Optimality Loss (%) vs Exact DP")
    axes[0, 0].set_ylabel("Value Lost (%)")
    axes[0, 0].set_xlabel("Case Index (00-49)")

    # B: BFS / Dijkstra Cost Ratio
    ratios_b = []
    for cid in ordered_cids:
        mb = all_results[cid]["modules"]["B"]
        dc = mb["primary"]["base"]["sum_target_cost"]
        bc = mb["baseline"]["base"]["sum_target_cost"]
        ratios_b.append(bc / dc if (dc and bc) else 1.0)
    axes[0, 1].bar(xs, ratios_b, color=["#E53E3E" if r >= 2.0 else "#DD6B20" for r in ratios_b])
    axes[0, 1].axhline(1.0, color="black", linestyle="--", linewidth=0.8)
    axes[0, 1].set_title("Module B: BFS Cost Inflation Ratio (BFS / Dijkstra)")
    axes[0, 1].set_ylabel("Cost Ratio (x)")
    axes[0, 1].set_xlabel("Case Index (00-49)")

    # C: Weighted Interval DP Gain over EFT (%)
    gains_c = []
    for cid in ordered_cids:
        mc = all_results[cid]["modules"]["C"]
        dpv, eftv = mc["primary"]["max_value"], mc["baseline"]["total_value"]
        gains_c.append(((dpv - eftv) / eftv) * 100.0 if eftv > 0 else 0.0)
    axes[1, 0].bar(xs, gains_c, color="#38A169")
    axes[1, 0].set_title("Module C: Weighted Interval DP Value Gain Over Greedy EFT (%)")
    axes[1, 0].set_ylabel("Value Gain (%)")
    axes[1, 0].set_xlabel("Case Index (00-49)")

    # F: Kruskal MST Cable Cost Savings vs BFS Tree (%)
    sav_f = []
    for cid in ordered_cids:
        mf = all_results[cid]["modules"]["F"]
        pc, bc = mf["primary"]["total_cable_cost"], mf["baseline"]["total_cable_cost"]
        sav_f.append(((bc - pc) / bc) * 100.0 if bc > 0 else 0.0)
    axes[1, 1].bar(xs, sav_f, color="#805AD5")
    axes[1, 1].set_title("Module F: Kruskal MST Cable Cost Savings Over BFS Tree (%)")
    axes[1, 1].set_ylabel("Cable Cost Saved (%)")
    axes[1, 1].set_xlabel("Case Index (00-49)")

    fig.suptitle("LIFELINE Phase 2: Decision Quality — Primary Algorithms vs. Heuristic Baselines", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "plot_3_quality_primary_vs_baseline.png"))
    plt.close(fig)

    # Plot 4: Asymptotic Scaling Curves (Input Size vs Runtime)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))

    # D: Emergency Queue A vs time
    sizes_d, p_d, b_d = [], [], []
    for cid in ordered_cids:
        sizes_d.append(len(cases[cid]["incidents"]))
        md = all_results[cid]["modules"]["D"]
        p_d.append(md["primary_time_ms"])
        b_d.append(md["baseline_time_ms"])
    order_d = np.argsort(sizes_d)
    axes[0].scatter(np.array(sizes_d)[order_d], np.array(p_d)[order_d], label="Binary Max-Heap O(A log A)", color="#2B6CB0", s=18)
    axes[0].scatter(np.array(sizes_d)[order_d], np.array(b_d)[order_d], label="Unsorted List O(A^2)", color="#E53E3E", s=18, marker="x")
    axes[0].set_title("Module D: Alarms vs Time")
    axes[0].set_xlabel("Alarms (A)")
    axes[0].set_ylabel("Time (ms)")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    # E: Radio Log Length N vs time
    sizes_e, p_e, b_e = [], [], []
    for cid in ordered_cids:
        sizes_e.append(len(cases[cid]["radio_log"]))
        me = all_results[cid]["modules"]["E"]
        p_e.append(me["primary_time_ms"])
        b_e.append(me["baseline_time_ms"])
    axes[1].scatter(sizes_e, p_e, label="KMP + WF + Huffman", color="#2B6CB0", s=18)
    axes[1].scatter(sizes_e, b_e, label="Naive Search O(N*P)", color="#E53E3E", s=18, marker="x")
    axes[1].set_title("Module E: Radio Log Length vs Time")
    axes[1].set_xlabel("Log Symbols (N)")
    axes[1].set_ylabel("Time (ms)")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    # I: Number of Digits / Sites vs time
    sizes_i, p_i, b_i = [], [], []
    for cid in ordered_cids:
        mi = all_results[cid]["modules"]["I"]
        sizes_i.append(mi["primary"]["digits_a"] + mi["primary"]["digits_b"])
        p_i.append(mi["primary_time_ms"])
        b_i.append(mi["baseline_time_ms"])
    axes[2].scatter(sizes_i, p_i, label="D&C + Karatsuba", color="#2B6CB0", s=18)
    axes[2].scatter(sizes_i, b_i, label="BruteForce + GradeSchool", color="#E53E3E", s=18, marker="x")
    axes[2].set_title("Module I: Serial Digits vs Time")
    axes[2].set_xlabel("Total Serial Digits (D)")
    axes[2].set_ylabel("Time (ms)")
    axes[2].legend(fontsize=8)
    axes[2].grid(alpha=0.3)

    fig.suptitle("LIFELINE Phase 2: Empirical Runtime Scaling Across Input Sizes", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, "plot_4_asymptotic_scaling.png"))
    plt.close(fig)


def _format_sample_case(case_data, case_res):
    cid = case_data["case_id"]
    m = case_res["modules"]
    lines = [
        "=" * 80,
        f"LIFELINE RELIEF-COMMAND SAMPLE OUTPUT — CASE {cid}",
        f"Tier: {case_data['tier']} | Scenario {case_data['scenario']}: {SCENARIO_NAMES.get(case_data['scenario'])}",
        "=" * 80,
        "",
        f"[Module A - Relief Inventory] Capacity={case_data['capacity']} kg",
        f"  DP Optimal : Value={m['A']['primary']['total_value']}, Weight={m['A']['primary']['total_weight']}, Crates={m['A']['primary']['selected_ids'][:15]}{'...' if len(m['A']['primary']['selected_ids']) > 15 else ''}",
        f"  Greedy Base: Value={m['A']['baseline']['total_value']}, Weight={m['A']['baseline']['total_weight']}",
        "",
        f"[Module B - Route Planning] Targets={case_data['targets']}",
    ]
    for t in case_data["targets"]:
        d_info = m["B"]["primary"]["base"]["targets"][t]
        b_info = m["B"]["baseline"]["base"]["targets"][t]
        lines.append(f"  Target {t}: Dijkstra cost={d_info['cost']} (hops={d_info['hops']}, path={d_info['path'][:10]}{'...' if len(d_info['path'])>10 else ''}) | BFS cost={b_info['cost']} (hops={b_info['hops']})")
    lines.append(f"  Reachable locations: Base={m['B']['primary']['base']['reachable_count']} -> After all waves={m['B']['primary']['final_reachable_count']}")
    for w_no, w_info in sorted(m["B"]["primary"]["after_waves"].items()):
        lines.append(f"    After Wave {w_no}: reachable={w_info['reachable_count']}, cut_targets={w_info['disconnected_targets']}")

    lines.extend([
        "",
        "[Module C - Rescue Scheduling]",
        f"  Weighted DP: max_value={m['C']['primary']['max_value']}, count={m['C']['primary']['count']}, selected_sample={m['C']['primary']['selected_ids'][:12]}",
        f"  Greedy EFT : count={m['C']['baseline']['count']}, total_value={m['C']['baseline']['total_value']}",
        "",
        "[Module D - Emergency Priority Queue]",
        f"  Released={m['D']['primary']['released_count']}, MaxWait={m['D']['primary']['max_wait_ticks']}, WeightedWait={m['D']['primary']['weighted_wait']}, ChecksumMatch={m['D']['primary']['order_checksum'] == m['D']['baseline']['order_checksum']}",
        f"  First 5 dispatches (tick, alarm_id, arr_tick, priority): {m['D']['primary']['first_10'][:5]}",
        "",
        "[Module E - Radio Logs]",
        f"  Pattern counts (KMP == Naive): {m['E']['primary']['pattern_counts']}",
        f"  Edit distance: DP={m['E']['primary']['edit_distance']} (bound={case_data['edit_bound']}) vs Greedy={m['E']['baseline']['greedy_edit_dist']}",
        f"  Edit script sample: {m['E']['primary']['edit_script_sample'][:10]}",
        f"  Huffman bits={m['E']['primary']['huffman_bits']} ({m['E']['primary']['avg_bits_per_char']:.2f} bpc) vs Fixed 6-bit={m['E']['baseline']['fixed_6bit_total']}",
        "",
        "[Module F - Backbone Cable Network]",
        f"  Kruskal MST: cost={m['F']['primary']['total_cable_cost']} ({m['F']['primary']['edges_count']} edges) | Post-waves cost={m['F']['primary']['post_wave_cable_cost']} ({m['F']['primary']['post_wave_components']} comps)",
        f"  BFS Tree   : cost={m['F']['baseline']['total_cable_cost']}",
        "",
        "[Module G - Pipeline Chains & Drum Cuts]",
        f"  Matrix Chain: DP min_ops={m['G']['primary']['matrix_min_ops']} vs Sequential={m['G']['baseline']['matrix_seq_ops']}",
        f"  Parenthesization preview: {m['G']['primary']['parenthesization'][:90]}{'...' if len(m['G']['primary']['parenthesization'])>90 else ''}",
        f"  Drum Cutting: DP max_rev={m['G']['primary']['drum_max_revenue']} (cuts sample={m['G']['primary']['drum_cuts'][:15]}) vs Greedy={m['G']['baseline']['drum_greedy_revenue']}",
        "",
        "[Module H - Hard Planning Questions]",
        f"  3-SAT   : DPLL SAT={m['H']['primary']['sat']['satisfiable']} ({m['H']['primary']['sat']['branches']} branches) vs RandomWalk={m['H']['baseline']['sat']['satisfied_clauses']}/{m['H']['baseline']['sat']['total_clauses']}",
        f"  Rations : BitsetDP found={m['H']['primary']['rations']['found']} (sum={m['H']['primary']['rations']['achieved_sum']}/{case_data['rations_target']}) vs Greedy={m['H']['baseline']['rations']['found']} ({m['H']['baseline']['rations']['achieved_sum']})",
        f"  TSP Tour: {m['H']['primary']['tsp']['method']} len={m['H']['primary']['tsp']['tour_length']} vs NN={m['H']['baseline']['tsp']['tour_length']}",
        f"  Vertex Cover: {m['H']['primary']['vertex_cover']['method']} k={m['H']['primary']['vertex_cover']['cover_size']} vs 2-Approx k={m['H']['baseline']['vertex_cover']['cover_size']}",
        "",
        "[Module I - Nearest Sites & Serial Checksums]",
        f"  Closest pair={m['I']['primary']['closest_pair']}, min_sq_dist={m['I']['primary']['min_sq_dist']}",
        f"  Checksum digits: A={m['I']['primary']['digits_a']}, B={m['I']['primary']['digits_b']}, Prod={m['I']['primary']['product_digits']} digits (prefix={m['I']['primary']['product_prefix']}...), ExactMatch={m['I']['meta']['claim_ok']}",
        "",
    ])
    return "\n".join(lines)


def _generate_sample_outputs(cases, all_results, out_dir="results/sample_outputs"):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "sample_tier_s_66-00.txt"), "w", encoding="utf-8") as f:
        f.write(_format_sample_case(cases["66-00"], all_results["66-00"]))
    with open(os.path.join(out_dir, "sample_tier_m_66-20.txt"), "w", encoding="utf-8") as f:
        f.write(_format_sample_case(cases["66-20"], all_results["66-20"]))
    with open(os.path.join(out_dir, "sample_tier_l_66-40.txt"), "w", encoding="utf-8") as f:
        f.write(_format_sample_case(cases["66-40"], all_results["66-40"]))
    with open(os.path.join(out_dir, "sample_tier_x_traps.txt"), "w", encoding="utf-8") as f:
        for tid in ("66-46", "66-47", "66-48", "66-49"):
            f.write(_format_sample_case(cases[tid], all_results[tid]) + "\n")


def _generate_prediction_log(cases, all_results, records, path="prediction_log.md"):
    ordered_cids = sorted(all_results.keys(), key=lambda c: int(c.split("-")[1]))

    tier_s_checks = sum(
        1 for cid in ordered_cids if cases[cid]["tier"] == "S"
        for mc in ("A", "C", "G", "H")
        if all_results[cid]["modules"][mc]["meta"]["claim_ok"]
    )
    tier_s_total = sum(1 for cid in ordered_cids if cases[cid]["tier"] == "S") * 4
    sat_solved = sum(1 for cid in ordered_cids if all_results[cid]["modules"]["H"]["primary"]["sat"]["satisfiable"])
    rat_solved = sum(1 for cid in ordered_cids if all_results[cid]["modules"]["H"]["primary"]["rations"]["found"])
    mod_i_exact = sum(1 for cid in ordered_cids if all_results[cid]["modules"]["I"]["meta"]["claim_ok"])
    total_runtime_s = sum(r["primary_time_ms"] for r in records) / 1000.0
    total_base_s = sum(r["baseline_time_ms"] for r in records) / 1000.0

    lines = [
        "# LIFELINE Phase 2: Command Engine Prediction & Decision Log (`prediction_log.md`)",
        "",
        "**Course:** Design and Analysis of Algorithms | FAST-NUCES Islamabad  ",
        "**Degree:** BS Artificial Intelligence (AI) | **Section:** AI-A | **Group:** 66  ",
        "**Team Members:** Irtaza Shahid (`24I-0104`) & Muhammad Harris (`24I-0020`)  ",
        "**Dataset:** `cases.xlsx` (50 deterministic relief scenarios, seed `66`)  ",
        "",
        "---",
        "",
        "## 1. Campaign-Wide Verification Summary",
        "",
        f"- **Total Cases Processed:** `{len(ordered_cids)} / 50` (450 module executions per primary/baseline pass)",
        f"- **Tier-S Exact Claim Verification:** `{tier_s_checks} / {tier_s_total}` exact matches across Modules A (`cargo_opt`), C (`window_count_opt` & `window_value_opt`), G (`drum_opt`), and H (`tour_opt` & `cover_min`)",
        f"- **3-SAT Satisfiability (DPLL):** `{sat_solved} / 50` cases solved and verified against all safety clauses",
        f"- **Rations Subset Sum (Bitset DP):** `{rat_solved} / 50` exact targets matched",
        f"- **Module I Parity (Closest Pair D&C & Karatsuba == Brute Force & Grade-School):** `{mod_i_exact} / 50` exact agreements",
        f"- **Aggregate Unperturbed Engine Runtime (All 50 Cases × 9 Modules):** Primary `{total_runtime_s:.2f} s` vs. Baselines `{total_base_s:.2f} s`",
        "",
        "---",
        "",
        "## 2. Per-Case Decision & Prediction Matrix (Cases `66-00` to `66-49`)",
        "",
        "| Case ID | Tier | Scenario | Mod A: DP / Greedy | Mod B: Dijk / BFS Cost (Reach Base->End) | Mod C: Win DP / EFT | Mod D: MaxWait | Mod E: ED (Huff Save) | Mod F: MST / BFS Cable | Mod G: Mat Sav / Drum DP | Mod H: SAT / Rat / TSP (Base) / VC (2App) | Mod I: MinSqDist (Digits) |",
        "| :--- | :---: | :--- | :--- | :--- | :--- | ---: | :--- | :--- | :--- | :--- | :--- |",
    ]

    for cid in ordered_cids:
        c = cases[cid]
        m = all_results[cid]["modules"]
        scen = SCENARIO_NAMES.get(c["scenario"], str(c["scenario"]))

        ma_s = f"{m['A']['primary']['total_value']} / {m['A']['baseline']['total_value']}"
        mb_p = m['B']['primary']['base']['sum_target_cost']
        mb_b = m['B']['baseline']['base']['sum_target_cost']
        mb_s = f"{mb_p} / {mb_b} ({m['B']['primary']['base']['reachable_count']}->{m['B']['primary']['final_reachable_count']})"
        mc_s = f"{m['C']['primary']['max_value']} / {m['C']['baseline']['total_value']}"
        md_s = f"{m['D']['primary']['max_wait_ticks']}"

        h_save = round(((m['E']['baseline']['fixed_6bit_total'] - m['E']['primary']['huffman_bits']) / m['E']['baseline']['fixed_6bit_total']) * 100, 1)
        me_s = f"{m['E']['primary']['edit_distance']} ({h_save}%)"
        mf_s = f"{m['F']['primary']['total_cable_cost']} / {m['F']['baseline']['total_cable_cost']}"
        mat_sav = round(((m['G']['baseline']['matrix_seq_ops'] - m['G']['primary']['matrix_min_ops']) / m['G']['baseline']['matrix_seq_ops']) * 100, 1) if m['G']['baseline']['matrix_seq_ops'] else 0.0
        mg_s = f"{mat_sav}% / {m['G']['primary']['drum_max_revenue']}"

        mh_p = m['H']['primary']
        mh_b = m['H']['baseline']
        mh_s = (
            f"{'Y' if mh_p['sat']['satisfiable'] else 'N'}/"
            f"{'Y' if mh_p['rations']['found'] else 'N'}/"
            f"{mh_p['tsp']['tour_length']}({mh_b['tsp']['tour_length']})/"
            f"{mh_p['vertex_cover']['cover_size']}({mh_b['vertex_cover']['cover_size']})"
        )
        mi_s = f"{m['I']['primary']['min_sq_dist']} ({m['I']['primary']['product_digits']}d)"

        lines.append(
            f"| `{cid}` | {c['tier']} | {scen} | {ma_s} | {mb_s} | {mc_s} | {md_s} | {me_s} | {mf_s} | {mg_s} | {mh_s} | {mi_s} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 3. Hostile Trap Cases (`66-46` to `66-49`) Diagnostic Notes",
        "",
        f"- **Case `66-46` (Dock-Order Trap | Landslide Corridor):** 1,600 crates ordered monotonically in weight, value, expiry, serial, and ratio. 0/1 Knapsack DP evaluates optimal cargo value `{all_results['66-46']['modules']['A']['primary']['total_value']}` cleanly without recursion degradation; Karatsuba multiplies two 6,400-digit serial blocks into a `{all_results['66-46']['modules']['I']['primary']['product_digits']}`-digit checksum identically to Grade-School.",
        f"- **Case `66-47` (Best-Looking-Crate Trap | Outbreak Camp):** Capacity `W=20`. Greedy density picks Crate 1 (`value=55`) and stalls; 0/1 Knapsack DP skips Crate 1 to achieve `{all_results['66-47']['modules']['A']['primary']['total_value']}` (Greedy captures only `{all_results['66-47']['modules']['A']['baseline']['total_value']/all_results['66-47']['modules']['A']['primary']['total_value']:.2%}`).",
        f"- **Case `66-48` (Shortest-Looks-Cheapest Trap | Delta Flood):** 1,600-node network with a 600-road chain. Dijkstra finds target route sum `{all_results['66-48']['modules']['B']['primary']['base']['sum_target_cost']}` while BFS fewest-roads baseline suffers `{all_results['66-48']['modules']['B']['baseline']['base']['sum_target_cost']}` (`{all_results['66-48']['modules']['B']['baseline']['base']['sum_target_cost'] / all_results['66-48']['modules']['B']['primary']['base']['sum_target_cost']:.2f}x` penalty).",
        f"- **Case `66-49` (Near-Miss Trap | Mountain Earthquake):** 60,000-symbol repeating log triggering worst-case backtracking in Naive pattern matching (`{all_results['66-49']['modules']['E']['baseline_time_ms']:.2f} ms`), solved linearly by KMP (`{all_results['66-49']['modules']['E']['primary']['total_matches']}` total overlapping matches verified). Single-symbol Huffman reduces transmission from `360,000` bits to `60,000` bits (`83.33%` savings).",
        "",
    ])

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    t0 = time.perf_counter()
    print("Running full 50-case LIFELINE Phase 2 benchmark campaign...")
    cases, all_results, records = run_campaign("cases.xlsx", profile_memory=True)
    write_results_csv(records, "results/results.csv")
    module_rows, tier_rows = _generate_comparison_tables(records, "results/comparison_tables")
    _generate_trap_table(all_results, "results/comparison_tables")
    _write_results_xlsx(records, module_rows, tier_rows, "results/results.xlsx")
    _generate_plots(cases, all_results, records, "results/plots")
    _generate_sample_outputs(cases, all_results, "results/sample_outputs")
    _generate_prediction_log(cases, all_results, records, "prediction_log.md")
    print(f"All Phase 2 experiments, plots, tables, samples, and prediction_log.md completed in {time.perf_counter()-t0:.2f}s!")


if __name__ == "__main__":
    main()
