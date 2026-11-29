"""
LIFELINE Module A: Relief Inventory Optimization (0/1 Knapsack)
Author: Irtaza Shahid (24I-0104) | Section AI-A | BS Artificial Intelligence

Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)
Implements exact 0/1 Knapsack DP (GCD-scaled weights with compact backtracking)
and a value-to-weight greedy baseline.
"""

import math


def solve_primary(case_data: dict) -> dict:
    """Solve exact 0/1 Knapsack using GCD-scaled bottom-up DP."""
    crates = case_data.get("crates", [])
    capacity = int(case_data.get("capacity", 0))

    if not crates or capacity <= 0:
        return {
            "total_value": 0,
            "total_weight": 0,
            "selected_ids": [],
            "capacity": capacity,
        }

    # Scale weights and capacity by their GCD to minimize DP table width and memory.
    g = math.gcd(capacity, *(int(c["weight"]) for c in crates))
    if g <= 0:
        g = 1
    w_cap = capacity // g

    n = len(crates)
    scaled_weights = [int(c["weight"]) // g for c in crates]
    values = [int(c["value"]) for c in crates]

    dp = [0] * (w_cap + 1)
    keep = [bytearray(w_cap + 1) for _ in range(n)]

    for i in range(n):
        w_i = scaled_weights[i]
        v_i = values[i]
        if w_i > w_cap:
            continue
        row = keep[i]
        for c in range(w_cap, w_i - 1, -1):
            cand = dp[c - w_i] + v_i
            if cand > dp[c]:
                dp[c] = cand
                row[c] = 1

    # Reconstruct selected crate IDs from the keep table.
    selected_ids = []
    total_value = 0
    total_weight = 0
    rem = w_cap
    for i in range(n - 1, -1, -1):
        if keep[i][rem]:
            crate = crates[i]
            selected_ids.append(int(crate["crate_id"]))
            total_value += int(crate["value"])
            total_weight += int(crate["weight"])
            rem -= scaled_weights[i]

    selected_ids.sort()
    return {
        "total_value": total_value,
        "total_weight": total_weight,
        "selected_ids": selected_ids,
        "capacity": capacity,
    }


def solve_baseline(case_data: dict) -> dict:
    """Solve 0/1 Knapsack heuristically via greedy value/weight density."""
    crates = case_data.get("crates", [])
    capacity = int(case_data.get("capacity", 0))

    if not crates or capacity <= 0:
        return {
            "total_value": 0,
            "total_weight": 0,
            "selected_ids": [],
            "capacity": capacity,
        }

    ordered = sorted(
        crates,
        key=lambda c: (-int(c["value"]) / int(c["weight"]), int(c["weight"]), int(c["crate_id"])),
    )

    total_value = 0
    total_weight = 0
    selected_ids = []
    for c in ordered:
        w = int(c["weight"])
        if total_weight + w <= capacity:
            total_weight += w
            total_value += int(c["value"])
            selected_ids.append(int(c["crate_id"]))

    selected_ids.sort()
    return {
        "total_value": total_value,
        "total_weight": total_weight,
        "selected_ids": selected_ids,
        "capacity": capacity,
    }


def run(case_data: dict) -> dict:
    """Execute both primary and baseline solvers and return comparison summary."""
    primary = solve_primary(case_data)
    baseline = solve_baseline(case_data)

    prim = primary["total_value"]
    base = baseline["total_value"]
    gap_pct = round((1 - base / prim) * 100, 2) if prim else 0.0

    return {
        "module": "A",
        "primary": primary,
        "baseline": baseline,
        "summary": {
            "primary_value": prim,
            "baseline_value": base,
            "gap_pct": gap_pct,
            "baseline_optimal": base == prim,
        },
    }
