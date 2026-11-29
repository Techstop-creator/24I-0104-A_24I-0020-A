"""
LIFELINE Module D: Emergency Priority Dispatch Queue
Author: Irtaza Shahid (24I-0104) | Section AI-A | BS Artificial Intelligence

Design and Analysis of Algorithms - Phase 2 (FAST-NUCES Islamabad, Group 66)
Implements an O(A log A) binary max-heap priority dispatcher (with FIFO
arrival-tick and alarm_id tie-breaking) and an O(A^2) linear-scan baseline.
"""

import heapq


def _prepare_incidents(case_data: dict) -> list[tuple[int, int, int]]:
    """Return incidents sorted by (tick, alarm_id) as (tick, alarm_id, priority)."""
    raw = case_data.get("incidents", [])
    prepared = [
        (int(inc["tick"]), int(inc["alarm_id"]), int(inc["priority"]))
        for inc in raw
    ]
    prepared.sort(key=lambda item: (item[0], item[1]))
    return prepared


def _summarize_releases(released: list[tuple[int, int, int, int]]) -> dict:
    """Compute dispatch summary metrics from released (t, alarm_id, arr_t, prio) tuples."""
    if not released:
        return {
            "released_count": 0,
            "total_wait_ticks": 0,
            "max_wait_ticks": 0,
            "weighted_wait": 0,
            "last_tick": 0,
            "first_10": [],
            "order_checksum": 0,
        }

    total_wait = 0
    max_wait = 0
    weighted_wait = 0
    checksum = 0

    for idx, (rel_t, aid, arr_t, prio) in enumerate(released):
        wait = rel_t - arr_t
        total_wait += wait
        if wait > max_wait:
            max_wait = wait
        weighted_wait += prio * wait
        checksum += (idx + 1) * aid

    return {
        "released_count": len(released),
        "total_wait_ticks": total_wait,
        "max_wait_ticks": max_wait,
        "weighted_wait": weighted_wait,
        "last_tick": released[-1][0],
        "first_10": released[:10],
        "order_checksum": checksum,
    }


def solve_primary(case_data: dict) -> dict:
    """Simulate emergency dispatch using a binary max-heap via heapq."""
    incidents = _prepare_incidents(case_data)
    n = len(incidents)
    if n == 0:
        return _summarize_releases([])

    heap = []
    released = []
    idx = 0
    t = incidents[0][0]

    while idx < n or heap:
        if not heap and idx < n and t < incidents[idx][0]:
            t = incidents[idx][0]

        while idx < n and incidents[idx][0] <= t:
            arr_t, aid, prio = incidents[idx]
            heapq.heappush(heap, (-prio, arr_t, aid))
            idx += 1

        neg_prio, arr_t, aid = heapq.heappop(heap)
        released.append((t, aid, arr_t, -neg_prio))
        t += 1

    return _summarize_releases(released)


def solve_baseline(case_data: dict) -> dict:
    """Simulate emergency dispatch using an unsorted list with O(A) linear scan."""
    incidents = _prepare_incidents(case_data)
    n = len(incidents)
    if n == 0:
        return _summarize_releases([])

    buf = []
    released = []
    idx = 0
    t = incidents[0][0]

    while idx < n or buf:
        if not buf and idx < n and t < incidents[idx][0]:
            t = incidents[idx][0]

        while idx < n and incidents[idx][0] <= t:
            arr_t, aid, prio = incidents[idx]
            buf.append((prio, arr_t, aid))
            idx += 1

        best_idx = min(
            range(len(buf)),
            key=lambda j: (-buf[j][0], buf[j][1], buf[j][2]),
        )
        prio, arr_t, aid = buf[best_idx]
        buf[best_idx] = buf[-1]
        buf.pop()

        released.append((t, aid, arr_t, prio))
        t += 1

    return _summarize_releases(released)


def run(case_data: dict) -> dict:
    """Execute both heap primary and linear-scan baseline dispatchers."""
    primary = solve_primary(case_data)
    baseline = solve_baseline(case_data)

    orders_match = (
        primary["released_count"] == baseline["released_count"]
        and primary["total_wait_ticks"] == baseline["total_wait_ticks"]
        and primary["max_wait_ticks"] == baseline["max_wait_ticks"]
        and primary["weighted_wait"] == baseline["weighted_wait"]
        and primary["last_tick"] == baseline["last_tick"]
        and primary["order_checksum"] == baseline["order_checksum"]
    )

    return {
        "module": "D",
        "primary": primary,
        "baseline": baseline,
        "summary": {
            "released_count": primary["released_count"],
            "total_wait_ticks": primary["total_wait_ticks"],
            "max_wait_ticks": primary["max_wait_ticks"],
            "weighted_wait": primary["weighted_wait"],
            "last_tick": primary["last_tick"],
            "orders_match": orders_match,
        },
    }
