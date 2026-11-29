"""
LIFELINE Validation Layer (Phase 2)
Validates loaded CaseData objects prior to executing decision modules,
ensuring structural, referential, and numerical preconditions hold.

Design and Analysis of Algorithms - Phase 2
FAST-NUCES Islamabad | BS Artificial Intelligence | Section AI-A
Team: Irtaza Shahid (24I-0104), Muhammad Harris (24I-0020)
"""

from collections import deque


class ValidationError(ValueError):
    """Raised when a LIFELINE case fails structural or numerical validation."""


REQUIRED_CASE_KEYS = (
    "case_id", "case_no", "tier", "scenario", "capacity", "targets",
    "edit_bound", "tour_length", "sensor_nodes", "sensor_k",
    "safety_vars", "rations_target", "crates", "locations", "roads",
    "waves", "radio_log", "radio_patterns", "radio_reports", "windows",
    "incidents", "sites", "tour", "pipeline_dims", "drum_prices",
    "sensor_edges", "sensor_cover", "safety_rules", "safety_planted",
    "rations",
)


def validate_case(case_data):
    """
    Validate a single loaded case dictionary.
    Returns (True, []) if valid, or raises ValidationError if strict=True.
    We return a tuple (is_valid, errors) by default; call assert_valid_case() to raise.
    """
    errors = []

    if not isinstance(case_data, dict):
        return False, ["Case data must be a dictionary."]

    missing = [k for k in REQUIRED_CASE_KEYS if k not in case_data]
    if missing:
        return False, [f"Missing required keys: {missing}"]

    cid = case_data["case_id"]

    # 1. Capacity & Crates
    cap = case_data["capacity"]
    if not isinstance(cap, int) or cap <= 0:
        errors.append(f"{cid}: capacity must be a positive integer, got {cap}")
    crates = case_data["crates"]
    if not crates:
        errors.append(f"{cid}: crates list cannot be empty")
    for cr in crates:
        if cr["weight"] <= 0 or cr["value"] < 0:
            errors.append(f"{cid}: invalid crate {cr.get('crate_id')} weight={cr['weight']} value={cr['value']}")

    # 2. Locations & Roads & Connectivity
    locs = case_data["locations"]
    V = len(locs)
    if V < 2:
        errors.append(f"{cid}: must have at least 2 locations, got {V}")
    loc_map = {l["loc_id"]: l for l in locs}
    if set(loc_map.keys()) != set(range(V)):
        errors.append(f"{cid}: location IDs must be consecutive 0..{V-1}")
    elif loc_map[0]["type"] != "D" or loc_map[0]["penalty"] != 0:
        errors.append(f"{cid}: location 0 (HQ) must be type 'D' with penalty 0")

    for t in case_data["targets"]:
        if t not in loc_map or t == 0:
            errors.append(f"{cid}: invalid target location {t}")

    roads = case_data["roads"]
    road_ids = set()
    adj = {i: [] for i in range(V)}
    for r in roads:
        rn, u, v = r["road_no"], r["u"], r["v"]
        if rn in road_ids:
            errors.append(f"{cid}: duplicate road_no {rn}")
        road_ids.add(rn)
        if u not in loc_map or v not in loc_map or u == v:
            errors.append(f"{cid}: invalid road endpoints ({u}, {v}) on road {rn}")
        else:
            adj[u].append(v)
            adj[v].append(u)
        if r["minutes"] <= 0 or r["cable"] <= 0:
            errors.append(f"{cid}: road {rn} minutes/cable must be positive")

    if V >= 2 and not errors:
        visited = {0}
        q = deque([0])
        while q:
            curr = q.popleft()
            for nxt in adj[curr]:
                if nxt not in visited:
                    visited.add(nxt)
                    q.append(nxt)
        if len(visited) != V:
            errors.append(f"{cid}: base road network disconnected ({len(visited)}/{V} reachable)")

    # 3. Waves disjointness & bounds
    seen_wave_roads = set()
    for w_no, r_list in case_data["waves"].items():
        for rn in r_list:
            if rn not in road_ids:
                errors.append(f"{cid}: wave {w_no} references unknown road {rn}")
            if rn in seen_wave_roads:
                errors.append(f"{cid}: road {rn} closed in multiple waves")
            seen_wave_roads.add(rn)

    # 4. Radio data
    if not case_data["radio_log"]:
        errors.append(f"{cid}: radio_log is empty")
    if len(case_data["radio_patterns"]) != 6:
        errors.append(f"{cid}: expected 6 radio patterns, got {len(case_data['radio_patterns'])}")

    # 5. Windows
    for w in case_data["windows"]:
        if not (0 <= w["start"] < w["finish"] <= 1440):
            errors.append(f"{cid}: invalid window [{w['start']}, {w['finish']}]")
        if w["value"] <= 0:
            errors.append(f"{cid}: window {w['window_id']} value must be positive")

    # 6. Incidents
    prev_tick = 0
    for inc in case_data["incidents"]:
        if inc["tick"] < prev_tick:
            errors.append(f"{cid}: incident tick decreased ({inc['tick']} < {prev_tick})")
        prev_tick = inc["tick"]
        if not (1 <= inc["priority"] <= 10):
            errors.append(f"{cid}: invalid incident priority {inc['priority']}")

    # 7. Pipeline & Drum
    dims = case_data["pipeline_dims"]
    if len(dims) < 2 or any(d <= 0 for d in dims):
        errors.append(f"{cid}: invalid pipeline_dims")
    drums = case_data["drum_prices"]
    if not drums or any(p <= 0 for p in drums.values()):
        errors.append(f"{cid}: invalid drum_prices")

    # 8. Hard planning structures
    n_sites = len(case_data["sites"])
    if n_sites < 2:
        errors.append(f"{cid}: need at least 2 sites")
    s_nodes = case_data["sensor_nodes"]
    for u, v in case_data["sensor_edges"]:
        if not (0 <= u < v < s_nodes):
            errors.append(f"{cid}: invalid sensor edge ({u}, {v})")
    n_vars = case_data["safety_vars"]
    for rule in case_data["safety_rules"]:
        lits = (rule["lit_1"], rule["lit_2"], rule["lit_3"])
        vars_in_rule = {abs(x) for x in lits}
        if len(vars_in_rule) != 3 or any(v < 1 or v > n_vars for v in vars_in_rule):
            errors.append(f"{cid}: invalid safety rule {rule.get('rule_no')}: {lits}")
    if case_data["rations_target"] <= 0:
        errors.append(f"{cid}: rations_target must be positive")

    return len(errors) == 0, errors


def assert_valid_case(case_data):
    """Validate a single case and raise ValidationError on failure."""
    ok, errors = validate_case(case_data)
    if not ok:
        raise ValidationError("; ".join(errors))
    return True


def validate_all_cases(cases):
    """Validate all loaded cases. Raises ValidationError if any fail."""
    all_errors = {}
    for cid, cdata in cases.items():
        ok, errs = validate_case(cdata)
        if not ok:
            all_errors[cid] = errs
    if all_errors:
        summary = "; ".join(f"{cid}: {errs[0]}" for cid, errs in list(all_errors.items())[:5])
        raise ValidationError(f"{len(all_errors)} case(s) failed validation: {summary}")
    return True
