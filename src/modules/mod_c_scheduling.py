"""
LIFELINE Module C: Rescue Scheduling (Weighted Interval Scheduling & Greedy EFT)

Author: Muhammad Harris (24I-0020) | Section AI-A | BS Artificial Intelligence
Course: Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)

Implements:
- Primary: Exact Weighted Interval Scheduling via Dynamic Programming + binary search
  (bisect_right) in O(M log M) time, maximizing total rescue window value, plus exact
  maximum schedulable count via Earliest Finish Time (solve_interval_count).
- Baseline: Greedy Earliest Finish Time (EFT) scheduling in O(M log M) time, maximizing
  window count rather than total value.
"""

from bisect import bisect_right


def solve_interval_count(windows: list[dict]) -> int:
    """
    Compute the exact maximum number of mutually compatible rescue windows
    using Greedy Earliest Finish Time (touching windows finish <= start are compatible).
    """
    if not windows:
        return 0
    sorted_w = sorted(windows, key=lambda w: (w["finish"], w["start"], w["window_id"]))
    count = 0
    last_finish = -1
    for w in sorted_w:
        if w["start"] >= last_finish:
            count += 1
            last_finish = w["finish"]
    return count


def solve_primary(case_data: dict) -> dict:
    """
    Exact Weighted Interval Scheduling DP in O(M log M).

    Sorts windows by (finish, start, window_id), finds the rightmost compatible
    predecessor via bisect_right, computes dp[i] = max(dp[i-1], value + dp[p]),
    and backtracks to recover sorted selected window_ids.
    """
    windows = case_data.get("windows", [])
    m = len(windows)
    if m == 0:
        return {
            "max_value": 0,
            "count": 0,
            "max_count": 0,
            "selected_ids": [],
        }

    sorted_w = sorted(windows, key=lambda w: (w["finish"], w["start"], w["window_id"]))
    finishes = [w["finish"] for w in sorted_w]

    dp = [0] * (m + 1)
    pred = [0] * (m + 1)
    chosen = [False] * (m + 1)

    for i in range(1, m + 1):
        w = sorted_w[i - 1]
        # Largest p in [0, i-1] such that all sorted_w[:p] finish <= w["start"]
        p = bisect_right(finishes, w["start"], 0, i - 1)
        pred[i] = p
        take_val = w["value"] + dp[p]
        if take_val > dp[i - 1]:
            dp[i] = take_val
            chosen[i] = True
        else:
            dp[i] = dp[i - 1]

    selected_ids = []
    idx = m
    while idx > 0:
        if chosen[idx]:
            selected_ids.append(sorted_w[idx - 1]["window_id"])
            idx = pred[idx]
        else:
            idx -= 1
    selected_ids.sort()

    max_count = solve_interval_count(sorted_w)

    return {
        "max_value": dp[m],
        "count": len(selected_ids),
        "max_count": max_count,
        "selected_ids": selected_ids,
    }


def solve_baseline(case_data: dict) -> dict:
    """
    Baseline Greedy Earliest Finish Time (EFT) scheduler.

    Sorts windows by (finish, start, window_id) and greedily selects every window
    with start >= last_finish. Maximizes window count, not total value.
    """
    windows = case_data.get("windows", [])
    if not windows:
        return {
            "count": 0,
            "total_value": 0,
            "selected_ids": [],
        }

    sorted_w = sorted(windows, key=lambda w: (w["finish"], w["start"], w["window_id"]))
    selected_ids = []
    total_value = 0
    last_finish = -1

    for w in sorted_w:
        if w["start"] >= last_finish:
            selected_ids.append(w["window_id"])
            total_value += w["value"]
            last_finish = w["finish"]

    selected_ids.sort()
    return {
        "count": len(selected_ids),
        "total_value": total_value,
        "selected_ids": selected_ids,
    }


def run(case_data: dict) -> dict:
    """Execute both primary (DP) and baseline (EFT) schedulers and summarize."""
    primary = solve_primary(case_data)
    baseline = solve_baseline(case_data)

    dp_value = primary["max_value"]
    eft_value = baseline["total_value"]
    dp_count = primary["count"]
    eft_count = baseline["count"]

    if eft_value > 0:
        value_gain_pct = round(((dp_value - eft_value) / eft_value) * 100.0, 2)
    else:
        value_gain_pct = 0.0

    return {
        "module": "C",
        "primary": primary,
        "baseline": baseline,
        "summary": {
            "dp_value": dp_value,
            "eft_value": eft_value,
            "eft_count": eft_count,
            "dp_count": dp_count,
            "value_gain_pct": value_gain_pct,
        },
    }
