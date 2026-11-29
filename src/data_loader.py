"""
LIFELINE Data Loader
Parses cases.xlsx into structured Python objects for all 50 cases.
Each case becomes a dict with keys for every sheet's data relevant to that case.

Design and Analysis of Algorithms - Phase 2
FAST-NUCES Islamabad | BS Artificial Intelligence | Section AI-A
Team: Irtaza Shahid (24I-0104), Muhammad Harris (24I-0020)
"""

import openpyxl
from collections import defaultdict


def load_workbook(path="cases.xlsx"):
    """Load cases.xlsx and return a dict mapping case_id -> CaseData."""
    wb = openpyxl.load_workbook(path, read_only=False, data_only=True)
    raw = _read_all_sheets(wb)
    wb.close()
    cases = _build_cases(raw)
    return cases


def _read_all_sheets(wb):
    """Read every sheet into a list of row-dicts keyed by sheet name."""
    data = {}
    for ws in wb.worksheets:
        name = ws.title
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            data[name] = []
            continue
        header = [str(c) for c in rows[0]]
        data[name] = [dict(zip(header, row)) for row in rows[1:]]
    return data


def _build_cases(raw):
    """Group sheet rows by case_id and assemble per-case structured dicts."""
    # Group every sheet's rows by case_id
    grouped = {}
    for sheet_name, rows in raw.items():
        by_case = defaultdict(list)
        for row in rows:
            cid = row.get("case_id")
            if cid is not None:
                by_case[str(cid)].append(row)
        grouped[sheet_name] = dict(by_case)

    case_ids = sorted(grouped.get("cases", {}).keys(),
                      key=lambda c: int(c.split("-")[1]) if "-" in c and c.split("-")[1].isdigit() else 0)

    cases = {}
    for cid in case_ids:
        meta_rows = grouped["cases"].get(cid, [])
        if not meta_rows:
            continue
        meta = meta_rows[0]

        case_no = int(meta["case_no"])
        tier = str(meta["tier"])
        scenario = int(meta["scenario"])

        c = {
            "case_id": cid,
            "group_seed": int(meta.get("group_seed", 66)),
            "case_no": case_no,
            "tier": tier,
            "scenario": scenario,
            "capacity": int(meta["capacity"]),
            "targets": [
                int(meta["target_0"]),
                int(meta["target_1"]),
                int(meta["target_2"]),
            ],
            "edit_bound": int(meta["edit_bound"]),
            "tour_length": int(meta["tour_length"]),
            "sensor_nodes": int(meta["sensor_nodes"]),
            "sensor_k": int(meta["sensor_k"]),
            "safety_vars": int(meta["safety_vars"]),
            "rations_target": int(meta["rations_target"]),
            # --- Per-sheet data ---
            "crates": _parse_crates(grouped, cid),
            "locations": _parse_locations(grouped, cid),
            "roads": _parse_roads(grouped, cid),
            "waves": _parse_waves(grouped, cid),
            "radio_log": _parse_radio_log(grouped, cid),
            "radio_patterns": _parse_radio_patterns(grouped, cid),
            "radio_reports": _parse_radio_reports(grouped, cid),
            "windows": _parse_windows(grouped, cid),
            "incidents": _parse_incidents(grouped, cid),
            "sites": _parse_sites(grouped, cid),
            "tour": _parse_tour(grouped, cid),
            "pipeline_dims": _parse_pipeline_dims(grouped, cid),
            "drum_prices": _parse_drum_prices(grouped, cid),
            "sensor_edges": _parse_sensor_edges(grouped, cid),
            "sensor_cover": _parse_sensor_cover(grouped, cid),
            "safety_rules": _parse_safety_rules(grouped, cid),
            "safety_planted": _parse_safety_planted(grouped, cid),
            "rations": _parse_rations(grouped, cid),
            "claims": _parse_claims(grouped, cid),
        }
        cases[cid] = c

    return cases


# ---- Sheet Parsers ----

def _parse_crates(grouped, cid):
    rows = grouped.get("crates", {}).get(cid, [])
    return [
        {
            "crate_id": int(r["crate_id"]),
            "cat": int(r["cat"]),
            "weight": int(r["weight"]),
            "value": int(r["value"]),
            "expiry": int(r["expiry"]),
            "serial": str(r["serial"]),
        }
        for r in rows
    ]


def _parse_locations(grouped, cid):
    rows = grouped.get("locations", {}).get(cid, [])
    return [
        {
            "loc_id": int(r["loc_id"]),
            "type": str(r["type"]),
            "penalty": int(r["penalty"]),
        }
        for r in rows
    ]


def _parse_roads(grouped, cid):
    rows = grouped.get("roads", {}).get(cid, [])
    return [
        {
            "road_no": int(r["road_no"]),
            "u": int(r["u"]),
            "v": int(r["v"]),
            "minutes": int(r["minutes"]),
            "cable": int(r["cable"]),
        }
        for r in rows
    ]


def _parse_waves(grouped, cid):
    rows = grouped.get("waves", {}).get(cid, [])
    result = defaultdict(list)
    for r in rows:
        result[int(r["wave_no"])].append(int(r["road_no"]))
    return dict(result)


def _parse_radio_log(grouped, cid):
    rows = grouped.get("radio_log", {}).get(cid, [])
    rows_sorted = sorted(rows, key=lambda r: int(r["part"]))
    return "".join(str(r["text"]) for r in rows_sorted)


def _parse_radio_patterns(grouped, cid):
    rows = grouped.get("radio_patterns", {}).get(cid, [])
    return [
        {
            "pattern_no": int(r["pattern_no"]),
            "pattern": str(r["pattern"]),
            "count": int(r["count"]),
        }
        for r in sorted(rows, key=lambda r: int(r["pattern_no"]))
    ]


def _parse_radio_reports(grouped, cid):
    rows = grouped.get("radio_reports", {}).get(cid, [])
    if not rows:
        return {"report_a": "", "report_b": ""}
    r = rows[0]
    return {"report_a": str(r["report_a"]), "report_b": str(r["report_b"])}


def _parse_windows(grouped, cid):
    rows = grouped.get("windows", {}).get(cid, [])
    return [
        {
            "window_id": int(r["window_id"]),
            "start": int(r["start"]),
            "finish": int(r["finish"]),
            "value": int(r["value"]),
        }
        for r in rows
    ]


def _parse_incidents(grouped, cid):
    rows = grouped.get("incidents", {}).get(cid, [])
    return [
        {
            "alarm_id": int(r["alarm_id"]),
            "tick": int(r["tick"]),
            "priority": int(r["priority"]),
        }
        for r in rows
    ]


def _parse_sites(grouped, cid):
    rows = grouped.get("sites", {}).get(cid, [])
    return [
        {
            "site_no": int(r["site_no"]),
            "x": int(r["x"]),
            "y": int(r["y"]),
        }
        for r in sorted(rows, key=lambda r: int(r["site_no"]))
    ]


def _parse_tour(grouped, cid):
    rows = grouped.get("tour", {}).get(cid, [])
    return [int(r["site_no"]) for r in sorted(rows, key=lambda r: int(r["step"]))]


def _parse_pipeline_dims(grouped, cid):
    rows = grouped.get("pipeline_dims", {}).get(cid, [])
    return [int(r["dim"]) for r in sorted(rows, key=lambda r: int(r["idx"]))]


def _parse_drum_prices(grouped, cid):
    rows = grouped.get("drum_prices", {}).get(cid, [])
    return {int(r["length"]): int(r["price"]) for r in rows}


def _parse_sensor_edges(grouped, cid):
    rows = grouped.get("sensor_edges", {}).get(cid, [])
    return [(int(r["u"]), int(r["v"])) for r in rows]


def _parse_sensor_cover(grouped, cid):
    rows = grouped.get("sensor_cover", {}).get(cid, [])
    return [int(r["node"]) for r in rows]


def _parse_safety_rules(grouped, cid):
    rows = grouped.get("safety_rules", {}).get(cid, [])
    return [
        {
            "rule_no": int(r["rule_no"]),
            "lit_1": int(r["lit_1"]),
            "lit_2": int(r["lit_2"]),
            "lit_3": int(r["lit_3"]),
        }
        for r in sorted(rows, key=lambda r: int(r["rule_no"]))
    ]


def _parse_safety_planted(grouped, cid):
    rows = grouped.get("safety_planted", {}).get(cid, [])
    return {int(r["switch"]): int(r["value"]) for r in rows}


def _parse_rations(grouped, cid):
    rows = grouped.get("rations", {}).get(cid, [])
    return [
        {
            "item": int(r["item"]),
            "value": int(r["value"]),
            "planted": int(r["planted"]),
        }
        for r in rows
    ]


def _parse_claims(grouped, cid):
    rows = grouped.get("claims", {}).get(cid, [])
    if not rows:
        return None
    r = rows[0]
    return {
        "cargo_opt": int(r["cargo_opt"]),
        "window_count_opt": int(r["window_count_opt"]),
        "window_value_opt": int(r["window_value_opt"]),
        "drum_opt": int(r["drum_opt"]),
        "tour_opt": int(r["tour_opt"]),
        "cover_min": int(r["cover_min"]),
    }


if __name__ == "__main__":
    cases = load_workbook("cases.xlsx")
    print(f"Loaded {len(cases)} cases.")
    for cid in sorted(cases.keys(), key=lambda c: int(c.split('-')[1]))[:3]:
        c = cases[cid]
        print(f"  {cid}: Tier={c['tier']}, Scenario={c['scenario']}, "
              f"Crates={len(c['crates'])}, Locs={len(c['locations'])}, "
              f"Roads={len(c['roads'])}, Windows={len(c['windows'])}")
