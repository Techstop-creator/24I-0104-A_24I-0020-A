"""
LIFELINE Module G: Chains & Cuts (Matrix Chain Multiplication & Drum Cutting)

Author: Muhammad Harris (24I-0020) | Section AI-A | BS Artificial Intelligence
Course: Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)

Implements:
- Subproblem 1 (Matrix Chain Multiplication):
  - Primary: Iterative 2D DP (O(n^3)) computing minimum scalar multiplications
    and optimal parenthesization string from split table s[i][j].
  - Baseline: Left-to-right sequential multiplication cost.
- Subproblem 2 (Drum Cutting):
  - Primary: Unbounded Rod/Drum Cutting DP (O(L^2)) maximizing total revenue
    and recovering the optimal cut lengths.
  - Baseline: Greedy price-density (price[j] / j descending, tiebreak larger j)
    cutting heuristic.
"""


def _format_parenthesization(s: list[list[int]], i: int, j: int) -> str:
    """Reconstruct optimal matrix chain parenthesization string from split table s."""
    if i == j:
        return f"M{i}"
    k = s[i][j]
    left = _format_parenthesization(s, i, k)
    right = _format_parenthesization(s, k + 1, j)
    return f"({left} * {right})"


def solve_matrix_chain_dp(dims: list[int]) -> tuple[int, str]:
    """
    Exact Matrix Chain Multiplication DP in O(n^3).

    dims has length n + 1: [d0, d1, ..., dn] for matrices M1..Mn where
    Mi has shape dims[i - 1] x dims[i].
    Returns (min_ops, parenthesization).
    """
    n = len(dims) - 1
    if n <= 0:
        return 0, ""
    if n == 1:
        return 0, "M1"

    m = [[0] * (n + 1) for _ in range(n + 1)]
    # Transpose mirror m_t[j][k] == m[k][j] turns inner column access into 1D lookup.
    m_t = [[0] * (n + 1) for _ in range(n + 1)]
    s = [[0] * (n + 1) for _ in range(n + 1)]

    for chain_len in range(2, n + 1):
        for i in range(1, n - chain_len + 2):
            j = i + chain_len - 1
            m_i = m[i]
            m_t_j = m_t[j]
            d_ij = dims[i - 1] * dims[j]

            best = m_i[i] + m_t_j[i + 1] + d_ij * dims[i]
            best_k = i
            for k in range(i + 1, j):
                cost = m_i[k] + m_t_j[k + 1] + d_ij * dims[k]
                if cost < best:
                    best = cost
                    best_k = k

            m_i[j] = best
            m_t_j[i] = best
            s[i][j] = best_k

    return m[1][n], _format_parenthesization(s, 1, n)


def solve_matrix_chain_seq(dims: list[int]) -> int:
    """Baseline left-to-right sequential multiplication cost: (((M1*M2)*M3)*...)."""
    n = len(dims) - 1
    if n <= 1:
        return 0
    d0 = dims[0]
    return sum(d0 * dims[k] * dims[k + 1] for k in range(1, n))


def solve_drum_cutting_dp(drum_prices: dict[int, int]) -> tuple[int, list[int]]:
    """
    Exact Unbounded Rod/Drum Cutting DP in O(L^2).

    Returns (max_revenue, optimal_cuts_sorted).
    """
    if not drum_prices:
        return 0, []

    length_limit = max(drum_prices.keys())
    dp = [0] * (length_limit + 1)
    first_cut = [0] * (length_limit + 1)

    for i in range(1, length_limit + 1):
        best_val = -1
        best_j = 0
        for j in range(1, i + 1):
            price = drum_prices.get(j)
            if price is not None:
                val = price + dp[i - j]
                if val > best_val:
                    best_val = val
                    best_j = j
        dp[i] = best_val if best_val >= 0 else 0
        first_cut[i] = best_j

    cuts = []
    rem = length_limit
    while rem > 0 and first_cut[rem] > 0:
        c = first_cut[rem]
        cuts.append(c)
        rem -= c
    cuts.sort()

    return dp[length_limit], cuts


def solve_drum_cutting_greedy(drum_prices: dict[int, int]) -> tuple[int, list[int]]:
    """
    Baseline Greedy density drum cutting.

    Sorts available lengths by (price[j] / j, j) descending and repeatedly cuts
    the highest-density fitting length.
    """
    if not drum_prices:
        return 0, []

    length_limit = max(drum_prices.keys())
    ranked = sorted(
        (j for j in drum_prices if j > 0),
        key=lambda j: (drum_prices[j] / j, j),
        reverse=True,
    )

    cuts = []
    revenue = 0
    rem = length_limit
    for j in ranked:
        price = drum_prices[j]
        while rem >= j:
            cuts.append(j)
            revenue += price
            rem -= j
        if rem == 0:
            break

    cuts.sort()
    return revenue, cuts


def solve_primary(case_data: dict) -> dict:
    """Run exact DP solvers for Matrix Chain Multiplication and Drum Cutting."""
    dims = case_data.get("pipeline_dims", [])
    drum_prices = case_data.get("drum_prices", {})

    min_ops, parenthesization = solve_matrix_chain_dp(dims)
    max_revenue, drum_cuts = solve_drum_cutting_dp(drum_prices)

    return {
        "matrix_min_ops": min_ops,
        "parenthesization": parenthesization,
        "drum_max_revenue": max_revenue,
        "drum_cuts": drum_cuts,
    }


def solve_baseline(case_data: dict) -> dict:
    """Run baseline sequential matrix multiplication and greedy density drum cutting."""
    dims = case_data.get("pipeline_dims", [])
    drum_prices = case_data.get("drum_prices", {})

    seq_ops = solve_matrix_chain_seq(dims)
    greedy_rev, greedy_cuts = solve_drum_cutting_greedy(drum_prices)

    return {
        "matrix_seq_ops": seq_ops,
        "drum_greedy_revenue": greedy_rev,
        "drum_cuts": greedy_cuts,
    }


def run(case_data: dict) -> dict:
    """Execute both primary and baseline solvers for Module G and summarize."""
    primary = solve_primary(case_data)
    baseline = solve_baseline(case_data)

    min_ops = primary["matrix_min_ops"]
    seq_ops = baseline["matrix_seq_ops"]
    if seq_ops > 0:
        matrix_savings_pct = round(((seq_ops - min_ops) / seq_ops) * 100.0, 2)
    else:
        matrix_savings_pct = 0.0

    dp_rev = primary["drum_max_revenue"]
    greedy_rev = baseline["drum_greedy_revenue"]
    if greedy_rev > 0:
        drum_gain_pct = round(((dp_rev - greedy_rev) / greedy_rev) * 100.0, 2)
    else:
        drum_gain_pct = 0.0

    return {
        "module": "G",
        "primary": primary,
        "baseline": baseline,
        "summary": {
            "matrix_min_ops": min_ops,
            "matrix_seq_ops": seq_ops,
            "matrix_savings_pct": matrix_savings_pct,
            "drum_max_revenue": dp_rev,
            "drum_greedy_revenue": greedy_rev,
            "drum_gain_pct": drum_gain_pct,
        },
    }
