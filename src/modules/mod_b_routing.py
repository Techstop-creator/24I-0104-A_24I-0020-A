"""
LIFELINE Module B: Evacuation Route Planning & Closure Simulation
Author: Irtaza Shahid (24I-0104) | Section AI-A | BS Artificial Intelligence

Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)
Implements Dijkstra's shortest-path algorithm with dynamic wave-closure
simulation and an unweighted BFS baseline evaluated under weighted edge costs.
"""

import heapq
from collections import deque


def _build_adjacency(locations: list, roads: list, closed_roads: set) -> dict:
    """Build directed adjacency lists with cost(u -> v) = minutes + penalty[v]."""
    penalties = {int(loc["loc_id"]): int(loc["penalty"]) for loc in locations}
    adj = {loc_id: [] for loc_id in penalties}

    for road in roads:
        rno = int(road["road_no"])
        if rno in closed_roads:
            continue
        u = int(road["u"])
        v = int(road["v"])
        mins = int(road["minutes"])
        if u in penalties and v in penalties:
            adj[u].append((v, mins + penalties[v], rno))
            adj[v].append((u, mins + penalties[u], rno))

    for u in adj:
        adj[u].sort(key=lambda edge: (edge[0], edge[1], edge[2]))
    return adj


def _reconstruct_path(parent: dict, target: int, source: int = 0) -> list[int]:
    """Reconstruct path from source to target using parent pointers."""
    if target not in parent:
        return []
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        if cur == source:
            break
        cur = parent[cur]
    path.reverse()
    return path if path and path[0] == source else []


def _dijkstra(adj: dict, targets: list[int], source: int = 0) -> dict:
    """Run Dijkstra from source and evaluate reachability and target paths."""
    if source not in adj:
        target_map = {t: {"cost": None, "path": [], "hops": None} for t in targets}
        return {"reachable_count": 0, "targets": target_map, "sum_target_cost": None}

    dist = {source: 0}
    parent = {source: None}
    heap = [(0, source)]

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, cost, _ in adj[u]:
            nd = d + cost
            if v not in dist or nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(heap, (nd, v))

    target_map = {}
    all_reachable = True
    total_cost = 0
    for t in targets:
        if t in dist:
            path = _reconstruct_path(parent, t, source)
            c = dist[t]
            target_map[t] = {"cost": c, "path": path, "hops": len(path) - 1}
            total_cost += c
        else:
            all_reachable = False
            target_map[t] = {"cost": None, "path": [], "hops": None}

    return {
        "reachable_count": len(dist),
        "targets": target_map,
        "sum_target_cost": total_cost if all_reachable else None,
    }


def solve_primary(case_data: dict) -> dict:
    """Run Dijkstra on the base network and across cumulative closure waves."""
    locations = case_data.get("locations", [])
    roads = case_data.get("roads", [])
    waves = case_data.get("waves", {})
    targets = [int(t) for t in case_data.get("targets", [])]

    closed_roads = set()
    base_adj = _build_adjacency(locations, roads, closed_roads)
    base_result = _dijkstra(base_adj, targets, source=0)

    after_waves = {}
    wave_nos = sorted(int(w) for w in waves.keys())
    for w_no in wave_nos:
        w_roads = waves[w_no] if w_no in waves else waves[str(w_no)]
        closed_roads.update(int(rno) for rno in w_roads)
        wave_adj = _build_adjacency(locations, roads, closed_roads)
        wave_res = _dijkstra(wave_adj, targets, source=0)
        disconnected = [t for t in targets if wave_res["targets"][t]["cost"] is None]
        after_waves[w_no] = {
            "reachable_count": wave_res["reachable_count"],
            "targets": wave_res["targets"],
            "disconnected_targets": disconnected,
        }

    final_reachable_count = (
        after_waves[wave_nos[-1]]["reachable_count"]
        if wave_nos
        else base_result["reachable_count"]
    )

    return {
        "base": base_result,
        "after_waves": after_waves,
        "final_reachable_count": final_reachable_count,
    }


def solve_baseline(case_data: dict) -> dict:
    """Run unweighted BFS from HQ (0) and score discovered paths by weighted cost."""
    locations = case_data.get("locations", [])
    roads = case_data.get("roads", [])
    targets = [int(t) for t in case_data.get("targets", [])]

    adj = _build_adjacency(locations, roads, set())
    if 0 not in adj:
        target_map = {t: {"cost": None, "path": [], "hops": None} for t in targets}
        return {"base": {"reachable_count": 0, "targets": target_map, "sum_target_cost": None}}

    visited = {0}
    parent = {0: None}
    step_cost = {0: 0}
    queue = deque([0])

    while queue:
        u = queue.popleft()
        for v, cost, _ in adj[u]:
            if v not in visited:
                visited.add(v)
                parent[v] = u
                step_cost[v] = cost
                queue.append(v)

    target_map = {}
    all_reachable = True
    total_cost = 0
    for t in targets:
        if t in visited:
            path = _reconstruct_path(parent, t, source=0)
            c = sum(step_cost[node] for node in path[1:])
            target_map[t] = {"cost": c, "path": path, "hops": len(path) - 1}
            total_cost += c
        else:
            all_reachable = False
            target_map[t] = {"cost": None, "path": [], "hops": None}

    return {
        "base": {
            "reachable_count": len(visited),
            "targets": target_map,
            "sum_target_cost": total_cost if all_reachable else None,
        }
    }


def run(case_data: dict) -> dict:
    """Execute both Dijkstra primary and BFS baseline solvers and summarize."""
    primary = solve_primary(case_data)
    baseline = solve_baseline(case_data)

    dijk_cost = primary["base"]["sum_target_cost"]
    bfs_cost = baseline["base"]["sum_target_cost"]
    cost_ratio = (
        round(bfs_cost / dijk_cost, 4)
        if (dijk_cost and bfs_cost is not None)
        else None
    )
    any_cut = any(
        bool(info["disconnected_targets"]) for info in primary["after_waves"].values()
    )

    return {
        "module": "B",
        "primary": primary,
        "baseline": baseline,
        "summary": {
            "base_sum_cost": dijk_cost,
            "bfs_sum_cost": bfs_cost,
            "cost_ratio": cost_ratio,
            "base_reachable": primary["base"]["reachable_count"],
            "final_reachable": primary["final_reachable_count"],
            "any_target_cut_after_waves": any_cut,
        },
    }
