"""
LIFELINE Module H: Hard Planning Questions
Implements exact and heuristic solvers for four NP-hard / classic hard subproblems:
  H1. Safety Rules (3-SAT): DPLL (Unit Propagation + Pure Literal + Most-Frequent) vs Random Walk (WalkSAT-style).
  H2. Rations (Subset Sum): Exact Bitset DP with layer reconstruction vs Greedy Largest-First.
  H3. TSP Closed Tour (Manhattan distance): Held-Karp DP / Branch & Bound / NN+2-Opt vs Nearest-Neighbor.
  H4. Sensor Vertex Cover: FPT Branch & Bound / Degree-Greedy+Prune+1-for-2 Swap vs 2-Approx Edge Matching.

Design and Analysis of Algorithms - Phase 2
FAST-NUCES Islamabad | BS Artificial Intelligence | Section AI-A
Author: Muhammad Harris (24I-0020) | Section AI-A | BS Artificial Intelligence
"""

import math
import random
import time
from collections import Counter


# ---------------------------------------------------------------------------
# H1. Safety Rules (3-SAT)
# ---------------------------------------------------------------------------

def _simplify_clauses(clauses, var, val):
    """Return simplified clause list after assigning `var = val` (0 or 1), or None on conflict."""
    true_lit = var if val == 1 else -var
    false_lit = -true_lit
    new_clauses = []
    for cl in clauses:
        if true_lit in cl:
            continue
        if false_lit in cl:
            reduced = tuple(x for x in cl if x != false_lit)
            if not reduced:
                return None
            new_clauses.append(reduced)
        else:
            new_clauses.append(cl)
    return new_clauses


def _dpll_solve(clauses, n_vars, branch_limit=100000):
    """
    Pure-Python DPLL solver with Unit Propagation, Pure Literal Elimination,
    and Most-Frequent-Variable branching.
    Returns (satisfiable, assignment_dict, branches_used).
    """
    branches = [0]

    def search(cur_clauses, assign):
        # 1. Unit Propagation + Pure Literal Elimination fixpoint
        while cur_clauses:
            # Unit propagation
            unit_lits = [cl[0] for cl in cur_clauses if len(cl) == 1]
            if unit_lits:
                for lit in unit_lits:
                    v = abs(lit)
                    val = 1 if lit > 0 else 0
                    if assign[v] != -1:
                        if assign[v] != val:
                            return None
                        continue
                    assign[v] = val
                    cur_clauses = _simplify_clauses(cur_clauses, v, val)
                    if cur_clauses is None:
                        return None
                continue

            # Pure literal elimination
            pos_counts = {}
            neg_counts = {}
            for cl in cur_clauses:
                for lit in cl:
                    if lit > 0:
                        pos_counts[lit] = pos_counts.get(lit, 0) + 1
                    else:
                        v = -lit
                        neg_counts[v] = neg_counts.get(v, 0) + 1

            pure_found = False
            all_vars = set(pos_counts.keys()) | set(neg_counts.keys())
            for v in all_vars:
                p = pos_counts.get(v, 0)
                n = neg_counts.get(v, 0)
                if p > 0 and n == 0:
                    assign[v] = 1
                    cur_clauses = _simplify_clauses(cur_clauses, v, 1)
                    pure_found = True
                    if cur_clauses is None:
                        return None
                elif n > 0 and p == 0:
                    assign[v] = 0
                    cur_clauses = _simplify_clauses(cur_clauses, v, 0)
                    pure_found = True
                    if cur_clauses is None:
                        return None
            if not pure_found:
                break

        if not cur_clauses:
            return assign

        if branches[0] >= branch_limit:
            return None

        # 2. Most-Frequent-Variable branching
        freq = {}
        pos_freq = {}
        for cl in cur_clauses:
            for lit in cl:
                v = abs(lit)
                freq[v] = freq.get(v, 0) + 1
                if lit > 0:
                    pos_freq[v] = pos_freq.get(v, 0) + 1

        best_var = max(freq, key=freq.__getitem__)
        first_val = 1 if pos_freq.get(best_var, 0) * 2 >= freq[best_var] else 0

        for val in (first_val, 1 - first_val):
            branches[0] += 1
            if branches[0] > branch_limit:
                return None
            next_clauses = _simplify_clauses(cur_clauses, best_var, val)
            if next_clauses is not None:
                next_assign = list(assign)
                next_assign[best_var] = val
                res = search(next_clauses, next_assign)
                if res is not None:
                    return res

        return None

    init_assign = [-1] * (n_vars + 1)
    result = search(list(clauses), init_assign)
    if result is None:
        return False, {}, branches[0]

    final_assign = {v: (result[v] if result[v] != -1 else 1) for v in range(1, n_vars + 1)}
    return True, final_assign, branches[0]


def _count_satisfied_clauses(clauses, assignment):
    """Count how many 3-SAT clauses are satisfied by `assignment`."""
    sat_count = 0
    for cl in clauses:
        for lit in cl:
            v = abs(lit)
            val = assignment.get(v, 0)
            if (lit > 0 and val == 1) or (lit < 0 and val == 0):
                sat_count += 1
                break
    return sat_count


def _solve_sat_primary(case_data):
    """Solve H1 Safety Rules (3-SAT) with DPLL."""
    n_vars = case_data["safety_vars"]
    clauses = [(r["lit_1"], r["lit_2"], r["lit_3"]) for r in case_data["safety_rules"]]
    satisfiable, assignment, branches = _dpll_solve(clauses, n_vars, branch_limit=100000)

    satisfied = _count_satisfied_clauses(clauses, assignment) if satisfiable else 0
    if satisfiable and satisfied != len(clauses):
        raise AssertionError(
            f"{case_data['case_id']}: DPLL assignment failed verification "
            f"({satisfied}/{len(clauses)} clauses satisfied)"
        )

    return {
        "satisfiable": satisfiable,
        "assignment": assignment,
        "satisfied_clauses": satisfied,
        "total_clauses": len(clauses),
        "branches": branches,
        "method": "DPLL",
    }


def _solve_sat_baseline(case_data, max_flips=100, seed=42):
    """Solve H1 Safety Rules (3-SAT) with bounded Random Walk (WalkSAT-style, 100 flips)."""
    n_vars = case_data["safety_vars"]
    clauses = [(r["lit_1"], r["lit_2"], r["lit_3"]) for r in case_data["safety_rules"]]
    rng = random.Random(seed)
    assignment = {v: rng.randint(0, 1) for v in range(1, n_vars + 1)}

    flips = 0
    for _ in range(max_flips):
        unsat = []
        for cl in clauses:
            ok = False
            for lit in cl:
                val = assignment[abs(lit)]
                if (lit > 0 and val == 1) or (lit < 0 and val == 0):
                    ok = True
                    break
            if not ok:
                unsat.append(cl)
        if not unsat:
            break
        chosen_clause = rng.choice(unsat)
        chosen_lit = rng.choice(chosen_clause)
        assignment[abs(chosen_lit)] ^= 1
        flips += 1

    satisfied = _count_satisfied_clauses(clauses, assignment)
    return {
        "satisfiable": satisfied == len(clauses),
        "assignment": assignment,
        "satisfied_clauses": satisfied,
        "total_clauses": len(clauses),
        "flips": flips,
        "method": f"RandomWalk-{max_flips}",
    }


# ---------------------------------------------------------------------------
# H2. Rations (Subset Sum)
# ---------------------------------------------------------------------------

def _solve_rations_primary(case_data):
    """Exact Bitset DP using Python big integers with O(N) layer reconstruction."""
    items = case_data["rations"]
    target = case_data["rations_target"]
    mask = (1 << (target + 1)) - 1

    dp = 1
    layers = [dp]
    for it in items:
        val = it["value"]
        if 0 <= val <= target:
            dp = (dp | (dp << val)) & mask
        layers.append(dp)

    exact_hit = bool((dp >> target) & 1)
    if exact_hit:
        rem = target
    else:
        rem = 0
        for s in range(target, -1, -1):
            if (dp >> s) & 1:
                rem = s
                break

    achieved_sum = rem
    chosen_items = []
    for i in range(len(items) - 1, -1, -1):
        val = items[i]["value"]
        if val <= rem and ((layers[i] >> (rem - val)) & 1):
            chosen_items.append(items[i]["item"])
            rem -= val

    chosen_items.reverse()
    if exact_hit and achieved_sum != target:
        raise AssertionError(f"{case_data['case_id']}: Subset sum mismatch {achieved_sum} != {target}")

    return {
        "found": exact_hit,
        "target": target,
        "achieved_sum": achieved_sum,
        "selected_items": chosen_items,
        "num_items": len(chosen_items),
        "method": "BitsetDP",
    }


def _solve_rations_baseline(case_data):
    """Greedy largest-first baseline for Subset Sum."""
    items = sorted(case_data["rations"], key=lambda it: (-it["value"], it["item"]))
    target = case_data["rations_target"]
    rem = target
    chosen_items = []
    achieved_sum = 0

    for it in items:
        val = it["value"]
        if val <= rem:
            chosen_items.append(it["item"])
            rem -= val
            achieved_sum += val

    return {
        "found": achieved_sum == target,
        "target": target,
        "achieved_sum": achieved_sum,
        "selected_items": chosen_items,
        "num_items": len(chosen_items),
        "method": "GreedyLargestFirst",
    }


# ---------------------------------------------------------------------------
# H3. TSP Closed Tour (Manhattan distance, starting at site 0)
# ---------------------------------------------------------------------------

def _build_manhattan_matrix(sites):
    """Build n x n Manhattan distance matrix for sites sorted by site_no."""
    ordered = sorted(sites, key=lambda s: s["site_no"])
    n = len(ordered)
    coords = [(s["x"], s["y"]) for s in ordered]
    dist = [[0] * n for _ in range(n)]
    for i in range(n):
        xi, yi = coords[i]
        row = dist[i]
        for j in range(i + 1, n):
            d = abs(xi - coords[j][0]) + abs(yi - coords[j][1])
            row[j] = d
            dist[j][i] = d
    return dist


def _tour_cost(tour, dist):
    """Compute closed tour length for permutation `tour`."""
    n = len(tour)
    if n <= 1:
        return 0
    total = dist[tour[-1]][tour[0]]
    for i in range(n - 1):
        total += dist[tour[i]][tour[i + 1]]
    return total


def _nearest_neighbor_tour(dist):
    """Construct closed tour starting at 0 via Nearest-Neighbor heuristic."""
    n = len(dist)
    if n <= 1:
        return list(range(n)), 0

    visited = [False] * n
    visited[0] = True
    tour = [0]
    curr = 0
    total = 0

    for _ in range(n - 1):
        row = dist[curr]
        best_nxt = -1
        best_d = 10**18
        for nxt in range(1, n):
            if not visited[nxt] and row[nxt] < best_d:
                best_d = row[nxt]
                best_nxt = nxt
        visited[best_nxt] = True
        tour.append(best_nxt)
        total += best_d
        curr = best_nxt

    total += dist[curr][0]
    return tour, total


def _two_opt_improve(tour, cost, dist):
    """Apply full 2-Opt local search to closed tour permutation starting at 0."""
    n = len(tour)
    if n < 4:
        return tour, cost

    tour = list(tour)
    improved = True
    while improved:
        improved = False
        for i in range(1, n - 1):
            a = tour[i - 1]
            b = tour[i]
            ab = dist[a][b]
            row_a = dist[a]
            row_b = dist[b]
            for j in range(i + 1, n):
                c = tour[j]
                d = tour[j + 1] if j + 1 < n else tour[0]
                delta = row_a[c] + row_b[d] - ab - dist[c][d]
                if delta < 0:
                    tour[i : j + 1] = reversed(tour[i : j + 1])
                    cost += delta
                    b = tour[i]
                    ab = dist[a][b]
                    row_b = dist[b]
                    improved = True
    return tour, cost


def _tsp_held_karp(dist):
    """Exact Held-Karp Bitmask DP O(n^2 2^n) for n <= 12."""
    n = len(dist)
    if n <= 1:
        return list(range(n)), 0
    if n == 2:
        return [0, 1], dist[0][1] + dist[1][0]

    m = n - 1
    size = 1 << m
    INF = 10**18
    dp = [[INF] * m for _ in range(size)]
    parent = [[-1] * m for _ in range(size)]

    row0 = dist[0]
    for i in range(m):
        dp[1 << i][i] = row0[i + 1]

    full_mask = size - 1
    for mask in range(1, size):
        dp_mask = dp[mask]
        rem_base = full_mask ^ mask
        bits = mask
        while bits:
            lsb_u = bits & -bits
            last = lsb_u.bit_length() - 1
            cur_cost = dp_mask[last]
            if cur_cost < INF:
                row_u = dist[last + 1]
                rem = rem_base
                while rem:
                    lsb_v = rem & -rem
                    nxt = lsb_v.bit_length() - 1
                    nmask = mask | lsb_v
                    ncost = cur_cost + row_u[nxt + 1]
                    if ncost < dp[nmask][nxt]:
                        dp[nmask][nxt] = ncost
                        parent[nmask][nxt] = last
                    rem ^= lsb_v
            bits ^= lsb_u

    best_cost = INF
    best_last = -1
    dp_full = dp[full_mask]
    for last in range(m):
        total = dp_full[last] + dist[last + 1][0]
        if total < best_cost:
            best_cost = total
            best_last = last

    rev_path = []
    mask = full_mask
    curr = best_last
    while curr != -1:
        rev_path.append(curr + 1)
        prev = parent[mask][curr]
        mask ^= (1 << curr)
        curr = prev

    tour = [0] + list(reversed(rev_path))
    return tour, best_cost


def _tsp_branch_and_bound(dist, node_budget=500000):
    """
    Exact Branch & Bound initialized with NN + 2-Opt upper bound and
    admissible min-outgoing-edge lower bound, bounded by `node_budget`.
    Returns (tour, cost, exact_finished).
    """
    n = len(dist)
    init_tour, best_cost = _nearest_neighbor_tour(dist)
    best_tour, best_cost = _two_opt_improve(init_tour, best_cost, dist)

    # Precompute sorted neighbor indices for fast lower-bound lookups
    sorted_nbrs = []
    for u in range(n):
        nbrs = sorted((dist[u][v], v) for v in range(n) if v != u)
        sorted_nbrs.append(nbrs)

    full_unvisited = (1 << n) - 2  # bits 1..n-1
    nodes = [0]
    aborted = [False]
    path = [0] * n

    def min_out_cost(u, allowed_mask):
        for d, v in sorted_nbrs[u]:
            if (allowed_mask >> v) & 1:
                return d
        return 0

    def dfs(curr, unvisited_mask, cost_so_far, depth):
        if aborted[0]:
            return
        nodes[0] += 1
        if nodes[0] > node_budget:
            aborted[0] = True
            return

        if unvisited_mask == 0:
            total = cost_so_far + dist[curr][0]
            if total < best_cost_ref[0]:
                best_cost_ref[0] = total
                best_tour_ref[0] = list(path)
            return

        # Admissible LB: curr must exit into unvisited; each u in unvisited must exit into (unvisited\{u})|{0}
        lb = cost_so_far + min_out_cost(curr, unvisited_mask)
        if lb >= best_cost_ref[0]:
            return

        rem = unvisited_mask
        all_dest = unvisited_mask | 1
        while rem:
            lsb = rem & -rem
            u = lsb.bit_length() - 1
            lb += min_out_cost(u, all_dest ^ lsb)
            if lb >= best_cost_ref[0]:
                return
            rem ^= lsb

        # Branch in nearest-first order from curr
        for d, nxt in sorted_nbrs[curr]:
            if (unvisited_mask >> nxt) & 1:
                if cost_so_far + d >= best_cost_ref[0]:
                    break
                path[depth] = nxt
                dfs(nxt, unvisited_mask ^ (1 << nxt), cost_so_far + d, depth + 1)
                if aborted[0]:
                    return

    best_cost_ref = [best_cost]
    best_tour_ref = [best_tour]
    dfs(0, full_unvisited, 0, 1)
    return best_tour_ref[0], best_cost_ref[0], (not aborted[0])


def _solve_tsp_primary(case_data):
    """Solve H3 TSP Closed Tour using exact DP / B&B for small n, NN+2Opt for large n."""
    dist = _build_manhattan_matrix(case_data["sites"])
    n = len(dist)

    if n <= 12:
        tour, length = _tsp_held_karp(dist)
        exact = True
        method = "HeldKarp-DP"
    elif n <= 16:
        tour, length, exact = _tsp_branch_and_bound(dist, node_budget=500000)
        method = "BranchAndBound" if exact else "BranchAndBound(budget)"
    else:
        nn_tour, nn_cost = _nearest_neighbor_tour(dist)
        tour, length = _two_opt_improve(nn_tour, nn_cost, dist)
        exact = False
        method = "NN+2Opt"

    if tour[0] != 0 or set(tour) != set(range(n)) or len(tour) != n:
        raise AssertionError(f"{case_data['case_id']}: Invalid TSP tour permutation")
    verified_len = _tour_cost(tour, dist)
    if verified_len != length:
        raise AssertionError(f"{case_data['case_id']}: TSP cost mismatch {length} != {verified_len}")

    return {
        "tour": tour,
        "tour_length": length,
        "num_sites": n,
        "exact": exact,
        "method": method,
    }


def _solve_tsp_baseline(case_data):
    """Solve H3 TSP Closed Tour using Nearest-Neighbor heuristic from site 0."""
    dist = _build_manhattan_matrix(case_data["sites"])
    tour, length = _nearest_neighbor_tour(dist)
    return {
        "tour": tour,
        "tour_length": length,
        "num_sites": len(dist),
        "exact": False,
        "method": "NearestNeighbor",
    }


# ---------------------------------------------------------------------------
# H4. Sensor Vertex Cover
# ---------------------------------------------------------------------------

def _verify_vertex_cover(edges, cover_set):
    """Verify every edge (u, v) has at least one endpoint in `cover_set`."""
    for u, v in edges:
        if u not in cover_set and v not in cover_set:
            return False
    return True


def _greedy_degree_prune(n, adj_sets):
    """
    Degree-greedy vertex cover + redundancy pruning + 1-for-2 local swap improvement.
    Works for any n; used as exact UB initializer (n <= 40) and primary solver (n > 40).
    """
    rem_adj = [set(s) for s in adj_sets]
    cover = set()

    # 1. Greedy highest uncovered degree
    while True:
        best_u = -1
        best_deg = 0
        for u in range(n):
            d = len(rem_adj[u])
            if d > best_deg:
                best_deg = d
                best_u = u
        if best_u == -1:
            break
        cover.add(best_u)
        for v in list(rem_adj[best_u]):
            rem_adj[v].discard(best_u)
        rem_adj[best_u].clear()

    # 2. Redundancy pruning (check lowest original degree vertices first)
    def prune_redundant(cov):
        for v in sorted(cov, key=lambda x: len(adj_sets[x])):
            if all(nbr in cov for nbr in adj_sets[v]):
                cov.remove(v)

    prune_redundant(cover)

    # 3. 1-for-2 local swap improvement:
    # If two non-adjacent vertices u1, u2 in cover each have the SAME single neighbor w outside cover,
    # replacing {u1, u2} with {w} preserves full coverage and shrinks cover size by 1.
    improved = True
    while improved:
        improved = False
        by_outside = {}
        for u in cover:
            outside = [x for x in adj_sets[u] if x not in cover]
            if len(outside) == 1:
                w = outside[0]
                by_outside.setdefault(w, []).append(u)

        for w, cands in by_outside.items():
            if len(cands) < 2:
                continue
            found_pair = None
            m = len(cands)
            for i in range(m):
                u1 = cands[i]
                for j in range(i + 1, m):
                    u2 = cands[j]
                    if u2 not in adj_sets[u1]:
                        found_pair = (u1, u2)
                        break
                if found_pair is not None:
                    break
            if found_pair is not None:
                u1, u2 = found_pair
                cover.remove(u1)
                cover.remove(u2)
                cover.add(w)
                prune_redundant(cover)
                improved = True
                break

    return sorted(cover)


def _vc_fpt_bnb(n, edges, init_cover):
    """
    Exact FPT Branch & Bound for Minimum Vertex Cover on n <= 40 using bitmask adjacency.
    Applies degree-1 reduction, matching + ceiling lower bounds, and highest-degree branching.
    """
    adj_mask = [0] * n
    for u, v in edges:
        if u != v:
            adj_mask[u] |= 1 << v
            adj_mask[v] |= 1 << u

    best_cover = list(init_cover)
    best_k = [len(best_cover)]
    best_ref = [best_cover]

    def remove_vertex(masks, w):
        nbrs = masks[w]
        masks[w] = 0
        bit_w = ~(1 << w)
        while nbrs:
            lsb = nbrs & -nbrs
            x = lsb.bit_length() - 1
            masks[x] &= bit_w
            nbrs ^= lsb

    def search(masks, cur_cover):
        # Degree-1 reduction (leaf rule): always pick the neighbor w of degree-1 vertex v
        reduced = True
        while reduced:
            reduced = False
            for v in range(n):
                m = masks[v]
                if m and (m & (m - 1)) == 0:  # deg == 1
                    w = m.bit_length() - 1
                    cur_cover.append(w)
                    if len(cur_cover) >= best_k[0]:
                        return
                    remove_vertex(masks, w)
                    reduced = True
                    break

        # Compute remaining edges and max-degree vertex
        max_deg = 0
        branch_u = -1
        total_deg = 0
        for u in range(n):
            d = masks[u].bit_count()
            if d > 0:
                total_deg += d
                if d > max_deg:
                    max_deg = d
                    branch_u = u

        if branch_u == -1:
            best_k[0] = len(cur_cover)
            best_ref[0] = list(cur_cover)
            return

        # Lower bound: max(greedy maximal matching size, ceil(edges / max_deg))
        rem = list(masks)
        matching = 0
        for u in range(n):
            if rem[u]:
                v = (rem[u] & -rem[u]).bit_length() - 1
                matching += 1
                remove_vertex(rem, u)
                remove_vertex(rem, v)

        rem_edges = total_deg // 2
        ceil_lb = (rem_edges + max_deg - 1) // max_deg
        if len(cur_cover) + max(matching, ceil_lb) >= best_k[0]:
            return

        # Branch 1: Include highest-degree vertex u
        if len(cur_cover) + 1 < best_k[0]:
            m1 = list(masks)
            remove_vertex(m1, branch_u)
            c1 = list(cur_cover)
            c1.append(branch_u)
            search(m1, c1)

        # Branch 2: Exclude u -> include all neighbors N(u) (only when |N(u)| > 1)
        nbrs_mask = masks[branch_u]
        deg_u = nbrs_mask.bit_count()
        if deg_u > 1 and len(cur_cover) + deg_u < best_k[0]:
            m2 = list(masks)
            c2 = list(cur_cover)
            bits = nbrs_mask
            while bits:
                lsb = bits & -bits
                w = lsb.bit_length() - 1
                c2.append(w)
                remove_vertex(m2, w)
                bits ^= lsb
            search(m2, c2)

    search(adj_mask, [])
    return sorted(best_ref[0])


def _solve_vc_primary(case_data):
    """Solve H4 Sensor Vertex Cover using FPT B&B (n <= 40) or DegreeGreedy+Prune (n > 40)."""
    n = case_data["sensor_nodes"]
    edges = case_data["sensor_edges"]
    adj_sets = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            adj_sets[u].add(v)
            adj_sets[v].add(u)

    greedy_cover = _greedy_degree_prune(n, adj_sets)
    if n <= 40:
        cover_nodes = _vc_fpt_bnb(n, edges, greedy_cover)
        exact = True
        method = "FPT-BranchAndBound"
    else:
        cover_nodes = greedy_cover
        exact = False
        method = "DegreeGreedy+Prune"

    cover_set = set(cover_nodes)
    if not _verify_vertex_cover(edges, cover_set):
        raise AssertionError(f"{case_data['case_id']}: Vertex cover failed edge verification")

    return {
        "cover_nodes": cover_nodes,
        "cover_size": len(cover_nodes),
        "num_nodes": n,
        "num_edges": len(edges),
        "exact": exact,
        "method": method,
    }


def _solve_vc_baseline(case_data):
    """Classic 2-Approximation edge-matching greedy baseline for Vertex Cover."""
    n = case_data["sensor_nodes"]
    edges = case_data["sensor_edges"]
    cover = set()
    for u, v in edges:
        if u not in cover and v not in cover:
            cover.add(u)
            cover.add(v)

    cover_nodes = sorted(cover)
    return {
        "cover_nodes": cover_nodes,
        "cover_size": len(cover_nodes),
        "num_nodes": n,
        "num_edges": len(edges),
        "exact": False,
        "method": "2Approx-Matching",
    }


# ---------------------------------------------------------------------------
# Public Module Interface
# ---------------------------------------------------------------------------

def solve_primary(case_data: dict) -> dict:
    """Run primary solvers for all 4 hard planning subproblems (H1..H4)."""
    return {
        "sat": _solve_sat_primary(case_data),
        "rations": _solve_rations_primary(case_data),
        "tsp": _solve_tsp_primary(case_data),
        "vertex_cover": _solve_vc_primary(case_data),
    }


def solve_baseline(case_data: dict) -> dict:
    """Run baseline solvers for all 4 hard planning subproblems (H1..H4)."""
    return {
        "sat": _solve_sat_baseline(case_data),
        "rations": _solve_rations_baseline(case_data),
        "tsp": _solve_tsp_baseline(case_data),
        "vertex_cover": _solve_vc_baseline(case_data),
    }


def run(case_data: dict) -> dict:
    """Execute primary and baseline solvers for Module H and return comparison summary."""
    t0 = time.perf_counter()
    primary = solve_primary(case_data)
    t_primary = time.perf_counter() - t0

    t1 = time.perf_counter()
    baseline = solve_baseline(case_data)
    t_baseline = time.perf_counter() - t1

    summary = {
        "case_id": case_data["case_id"],
        "tier": case_data["tier"],
        "primary_time_s": round(t_primary, 6),
        "baseline_time_s": round(t_baseline, 6),
        "sat_primary_ok": primary["sat"]["satisfiable"],
        "sat_baseline_ok": baseline["sat"]["satisfiable"],
        "sat_baseline_clauses": f"{baseline['sat']['satisfied_clauses']}/{baseline['sat']['total_clauses']}",
        "rations_primary_found": primary["rations"]["found"],
        "rations_baseline_found": baseline["rations"]["found"],
        "tsp_primary_length": primary["tsp"]["tour_length"],
        "tsp_baseline_length": baseline["tsp"]["tour_length"],
        "tsp_improvement": baseline["tsp"]["tour_length"] - primary["tsp"]["tour_length"],
        "vc_primary_size": primary["vertex_cover"]["cover_size"],
        "vc_baseline_size": baseline["vertex_cover"]["cover_size"],
    }

    return {
        "module": "H",
        "primary": primary,
        "baseline": baseline,
        "summary": summary,
    }
