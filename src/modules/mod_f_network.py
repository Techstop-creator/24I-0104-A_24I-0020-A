"""
LIFELINE Module F: Backbone Cable Network Planning (Minimum Spanning Tree)
Author: Irtaza Shahid (24I-0104) | Section AI-A | BS Artificial Intelligence

Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)
Implements Kruskal's MST via Disjoint Set Union (path compression + union by rank)
on both the base and post-wave networks, plus a BFS spanning-tree baseline.
"""

from collections import deque


class _DisjointSet:
    """Disjoint Set Union with path compression and union by rank."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.rank = [0] * n
        self.components = n

    def find(self, x: int) -> int:
        parent = self.parent
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return False
        rank = self.rank
        if rank[ra] < rank[rb]:
            self.parent[ra] = rb
        elif rank[ra] > rank[rb]:
            self.parent[rb] = ra
        else:
            self.parent[rb] = ra
            rank[ra] += 1
        self.components -= 1
        return True


def _kruskal_forest(loc_index: dict, roads: list) -> tuple[int, list[int], int]:
    """Compute minimum spanning forest via Kruskal's algorithm."""
    n = len(loc_index)
    if n == 0:
        return 0, [], 0

    dsu = _DisjointSet(n)
    ordered_roads = sorted(roads, key=lambda r: (int(r["cable"]), int(r["road_no"])))

    total_cost = 0
    edge_ids = []
    for r in ordered_roads:
        u = loc_index.get(int(r["u"]))
        v = loc_index.get(int(r["v"]))
        if u is None or v is None:
            continue
        if dsu.union(u, v):
            total_cost += int(r["cable"])
            edge_ids.append(int(r["road_no"]))
            if dsu.components == 1:
                break

    return total_cost, edge_ids, dsu.components


def solve_primary(case_data: dict) -> dict:
    """Compute base MST and post-all-waves minimum spanning forest via Kruskal."""
    locations = case_data.get("locations", [])
    roads = case_data.get("roads", [])
    waves = case_data.get("waves", {})

    loc_index = {int(loc["loc_id"]): idx for idx, loc in enumerate(locations)}
    n = len(loc_index)

    base_cost, base_edge_ids, base_components = _kruskal_forest(loc_index, roads)

    closed_roads = {int(rn) for r_list in waves.values() for rn in r_list}
    surviving_roads = [r for r in roads if int(r["road_no"]) not in closed_roads]
    post_cost, _, post_components = _kruskal_forest(loc_index, surviving_roads)

    return {
        "total_cable_cost": base_cost,
        "edges_count": len(base_edge_ids),
        "connected": base_components <= 1 if n > 0 else True,
        "edge_ids": base_edge_ids,
        "post_wave_cable_cost": post_cost,
        "post_wave_components": post_components,
    }


def solve_baseline(case_data: dict) -> dict:
    """Construct a BFS spanning tree from HQ (0) and sum selected cable costs."""
    locations = case_data.get("locations", [])
    roads = case_data.get("roads", [])

    loc_ids = {int(loc["loc_id"]) for loc in locations}
    n = len(loc_ids)
    if n == 0 or 0 not in loc_ids:
        return {
            "total_cable_cost": 0,
            "edges_count": 0,
            "connected": n == 0,
            "edge_ids": [],
        }

    adj = {loc_id: [] for loc_id in loc_ids}
    for r in roads:
        u = int(r["u"])
        v = int(r["v"])
        rno = int(r["road_no"])
        cable = int(r["cable"])
        if u in loc_ids and v in loc_ids:
            adj[u].append((v, rno, cable))
            adj[v].append((u, rno, cable))

    for u in adj:
        adj[u].sort(key=lambda edge: (edge[0], edge[1]))

    visited = {0}
    queue = deque([0])
    edge_ids = []
    total_cost = 0

    while queue:
        u = queue.popleft()
        for v, rno, cable in adj[u]:
            if v not in visited:
                visited.add(v)
                queue.append(v)
                edge_ids.append(rno)
                total_cost += cable

    return {
        "total_cable_cost": total_cost,
        "edges_count": len(edge_ids),
        "connected": len(visited) == n,
        "edge_ids": edge_ids,
    }


def run(case_data: dict) -> dict:
    """Execute Kruskal MST primary and BFS spanning-tree baseline and summarize."""
    primary = solve_primary(case_data)
    baseline = solve_baseline(case_data)

    prim_cost = primary["total_cable_cost"]
    base_cost = baseline["total_cable_cost"]
    savings = base_cost - prim_cost
    savings_pct = round((savings / base_cost) * 100, 2) if base_cost else 0.0

    return {
        "module": "F",
        "primary": primary,
        "baseline": baseline,
        "summary": {
            "primary_cable_cost": prim_cost,
            "baseline_cable_cost": base_cost,
            "savings": savings,
            "savings_pct": savings_pct,
            "base_connected": primary["connected"],
            "post_wave_cable_cost": primary["post_wave_cable_cost"],
            "post_wave_components": primary["post_wave_components"],
        },
    }
