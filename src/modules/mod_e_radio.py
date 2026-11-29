"""
LIFELINE Module E: Radio Logs (KMP Pattern Matching, Edit Distance & Huffman Coding)

Author: Muhammad Harris (24I-0020) | Section AI-A | BS Artificial Intelligence
Course: Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)

Implements:
- Subproblem 1 (Pattern Search, overlapping matches included):
  - Primary: Knuth-Morris-Pratt (KMP) in O(N + P) per pattern.
  - Baseline: Naive brute-force matcher in O(N * P) per pattern.
- Subproblem 2 (Report Comparison):
  - Primary: Wagner-Fischer 2D DP in O(L1 * L2) with full backtracking to emit an
    explicit edit script of KEEP / SUB / INS / DEL operations.
  - Baseline: Unaligned positional character comparison + length delta upper bound.
- Subproblem 3 (Compact Transmission):
  - Primary: Optimal prefix-free Huffman coding via heapq in O(S log S), safely
    handling single-symbol alphabets (e.g., Case 49).
  - Baseline: Fixed-width 6-bit per character encoding.
"""

import heapq
from collections import Counter


def compute_lps(pattern: str) -> list[int]:
    """Compute Longest Proper Prefix which is also Suffix (LPS) array in O(P)."""
    m = len(pattern)
    lps = [0] * m
    length = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length > 0:
            length = lps[length - 1]
        else:
            lps[i] = 0
            i += 1
    return lps


def kmp_search(text: str, pattern: str) -> list[int]:
    """Find all start indices of pattern in text (including overlaps) in O(N + P)."""
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return []

    lps = compute_lps(pattern)
    positions = []
    i = 0
    j = 0
    while i < n:
        if text[i] == pattern[j]:
            i += 1
            j += 1
            if j == m:
                positions.append(i - m)
                j = lps[j - 1]
        elif j > 0:
            j = lps[j - 1]
        else:
            i += 1
    return positions


def naive_search(text: str, pattern: str) -> list[int]:
    """Brute-force pattern search finding all start indices (including overlaps) in O(N * P)."""
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return []

    positions = []
    for i in range(n - m + 1):
        matched = True
        for j in range(m):
            if text[i + j] != pattern[j]:
                matched = False
                break
        if matched:
            positions.append(i)
    return positions


def wagner_fischer(report_a: str, report_b: str) -> tuple[int, list[tuple]]:
    """
    Compute exact Levenshtein edit distance via Wagner-Fischer 2D DP in O(L1 * L2)
    and backtrack to produce a full edit script of operations:
      ('KEEP', ch), ('SUB', ch_a, ch_b), ('INS', ch_b), ('DEL', ch_a).
    """
    m, n = len(report_a), len(report_b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        ch_a = report_a[i - 1]
        dp_i = dp[i]
        dp_prev = dp[i - 1]
        for j in range(1, n + 1):
            if ch_a == report_b[j - 1]:
                dp_i[j] = dp_prev[j - 1]
            else:
                best = dp_prev[j - 1]
                if dp_prev[j] < best:
                    best = dp_prev[j]
                if dp_i[j - 1] < best:
                    best = dp_i[j - 1]
                dp_i[j] = 1 + best

    ops = []
    i, j = m, n
    while i > 0 or j > 0:
        if i > 0 and j > 0 and report_a[i - 1] == report_b[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            ops.append(("KEEP", report_a[i - 1]))
            i -= 1
            j -= 1
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
            ops.append(("SUB", report_a[i - 1], report_b[j - 1]))
            i -= 1
            j -= 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            ops.append(("DEL", report_a[i - 1]))
            i -= 1
        else:
            ops.append(("INS", report_b[j - 1]))
            j -= 1

    ops.reverse()
    edit_distance = dp[m][n]
    non_keep = sum(1 for op in ops if op[0] != "KEEP")
    if non_keep != edit_distance:
        raise AssertionError(f"Edit script mismatch: {non_keep} != {edit_distance}")

    return edit_distance, ops


def greedy_edit_distance(report_a: str, report_b: str) -> int:
    """Unaligned positional character mismatch count + length difference."""
    mismatches = sum(1 for ca, cb in zip(report_a, report_b) if ca != cb)
    return mismatches + abs(len(report_a) - len(report_b))


def build_huffman_code(text: str) -> tuple[dict[str, str], int]:
    """
    Build an optimal prefix-free Huffman code table via heapq in O(S log S).

    Handles the degenerate single-symbol edge case by assigning code '0' (1 bit/char).
    Returns (code_table, total_encoded_bits).
    """
    if not text:
        return {}, 0

    counts = Counter(text)
    if len(counts) == 1:
        only_char = next(iter(counts))
        return {only_char: "0"}, counts[only_char]

    heap = []
    uid = 0
    for ch in sorted(counts):
        heapq.heappush(heap, (counts[ch], uid, ch))
        uid += 1

    while len(heap) > 1:
        f1, _, left = heapq.heappop(heap)
        f2, _, right = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, uid, (left, right)))
        uid += 1

    _, _, root = heap[0]
    code_table = {}
    stack = [(root, "")]
    while stack:
        node, prefix = stack.pop()
        if isinstance(node, str):
            code_table[node] = prefix
        else:
            left, right = node
            stack.append((right, prefix + "1"))
            stack.append((left, prefix + "0"))

    total_bits = sum(counts[ch] * len(code) for ch, code in code_table.items())
    return code_table, total_bits


def solve_primary(case_data: dict) -> dict:
    """
    Primary exact algorithms for Module E:
    KMP pattern matching, Wagner-Fischer edit distance + script, and Huffman coding.
    """
    radio_log = case_data.get("radio_log", "")
    patterns = sorted(case_data.get("radio_patterns", []), key=lambda p: p["pattern_no"])
    reports = case_data.get("radio_reports", {})
    report_a = reports.get("report_a", "")
    report_b = reports.get("report_b", "")

    pattern_counts = []
    pattern_first_pos = []
    for pat in patterns:
        positions = kmp_search(radio_log, pat["pattern"])
        pattern_counts.append(len(positions))
        pattern_first_pos.append(positions[0] if positions else None)

    edit_distance, ops = wagner_fischer(report_a, report_b)
    code_table, huffman_bits = build_huffman_code(radio_log)
    alphabet_used = len(code_table)
    avg_bits_per_char = (huffman_bits / len(radio_log)) if radio_log else 0.0

    return {
        "pattern_counts": pattern_counts,
        "pattern_first_pos": pattern_first_pos,
        "total_matches": sum(pattern_counts),
        "edit_distance": edit_distance,
        "edit_script_len": len(ops),
        "edit_script_sample": ops[:20],
        "huffman_bits": huffman_bits,
        "alphabet_used": alphabet_used,
        "avg_bits_per_char": avg_bits_per_char,
        "code_table": code_table,
    }


def solve_baseline(case_data: dict) -> dict:
    """
    Baseline algorithms for Module E:
    Naive O(N * P) matcher, positional greedy edit distance, and 6-bit fixed encoding.
    """
    radio_log = case_data.get("radio_log", "")
    patterns = sorted(case_data.get("radio_patterns", []), key=lambda p: p["pattern_no"])
    reports = case_data.get("radio_reports", {})
    report_a = reports.get("report_a", "")
    report_b = reports.get("report_b", "")

    pattern_counts = [len(naive_search(radio_log, pat["pattern"])) for pat in patterns]
    greedy_dist = greedy_edit_distance(report_a, report_b)
    fixed_6bit_total = 6 * len(radio_log)

    return {
        "pattern_counts": pattern_counts,
        "total_matches": sum(pattern_counts),
        "greedy_edit_dist": greedy_dist,
        "fixed_6bit_total": fixed_6bit_total,
    }


def run(case_data: dict) -> dict:
    """Execute both primary and baseline Module E pipelines and return summary."""
    primary = solve_primary(case_data)
    baseline = solve_baseline(case_data)

    fixed_bits = baseline["fixed_6bit_total"]
    huff_bits = primary["huffman_bits"]
    if fixed_bits > 0:
        compression_savings_pct = round(((fixed_bits - huff_bits) / fixed_bits) * 100.0, 2)
    else:
        compression_savings_pct = 0.0

    edit_bound = case_data.get("edit_bound")
    within_edit_bound = (
        primary["edit_distance"] <= edit_bound if edit_bound is not None else None
    )

    return {
        "module": "E",
        "primary": primary,
        "baseline": baseline,
        "summary": {
            "total_matches": primary["total_matches"],
            "patterns_matched_exact": primary["pattern_counts"] == baseline["pattern_counts"],
            "edit_distance": primary["edit_distance"],
            "greedy_edit_dist": baseline["greedy_edit_dist"],
            "edit_bound": edit_bound,
            "within_edit_bound": within_edit_bound,
            "huffman_bits": huff_bits,
            "fixed_6bit_total": fixed_bits,
            "compression_savings_pct": compression_savings_pct,
        },
    }
