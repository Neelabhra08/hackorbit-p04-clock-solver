"""Public timing-case schema, exact answers, and validation tests."""
import json
from pathlib import Path

import pytest

from hackorbit.case_protocol import Case, CaseFormatError
from p04_timing.case_runner import run_case, run_path
from p04_timing.case_schema import CASE_SCHEMA


def payload() -> dict[str, object]:
    return {
        "offsets": [5, 6, 7],
        "desk": [
            {"case": "c1", "time": 10},
            {"case": "c2", "time": 14},
            {"case": "c3", "time": 18},
        ],
        "dock": [
            {"van": "north", "time": 23},
            {"van": "south", "time": 26},
            {"van": "west", "time": 30},
        ],
        "trip_min": 4,
        "trip_max": 11,
    }


def case(data: dict[str, object] | None = None) -> Case:
    return Case(CASE_SCHEMA, "case-1", payload() if data is None else data)


def test_statement_case_has_exact_offset_results() -> None:
    result = run_case(case())
    assert result.status == "ok"
    assert result.answer["consistent_world_count"] == 4
    offsets = result.answer["offsets"]
    assert [item["status"] for item in offsets] == [
        "undetermined", "decisive", "decisive",
    ]
    assert [item["consistent_mapping_count"] for item in offsets] == [2, 1, 1]
    assert offsets[2]["mappings"] == [[
        {"van": "north", "case": "c1", "trip": 6},
        {"van": "south", "case": "c2", "trip": 5},
        {"van": "west", "case": "c3", "trip": 5},
    ]]
    assert result.evidence == ({
        "pruned_matches_exhaustive": True,
        "exhaustive_world_count": 18,
    },)


def test_custom_bounds_holdout_has_one_exact_mapping() -> None:
    data = {
        "offsets": [5],
        "desk": [{"case": "a", "time": 0}, {"case": "b", "time": 10}],
        "dock": [{"van": "north", "time": 20}, {"van": "south", "time": 25}],
        "trip_min": 4,
        "trip_max": 15,
    }
    result = run_case(case(data))
    offset = result.answer["offsets"][0]
    assert offset["status"] == "decisive"
    assert offset["consistent_mapping_count"] == 1
    assert offset["rejected_world_count"] == 1
    assert offset["mappings"] == [[
        {"van": "north", "case": "a", "trip": 15},
        {"van": "south", "case": "b", "trip": 10},
    ]]


def test_contradictory_offset_is_not_decisive() -> None:
    data = payload()
    data["offsets"] = [20]
    offset = run_case(case(data)).answer["offsets"][0]
    assert offset["status"] == "contradictory"
    assert offset["consistent_mapping_count"] == 0
    assert offset["mappings"] == []


def test_input_order_does_not_change_result() -> None:
    data = payload()
    data["offsets"] = [7, 5, 6]
    data["desk"] = list(reversed(data["desk"]))
    data["dock"] = list(reversed(data["dock"]))
    assert run_case(case(data)) == run_case(case())


def test_run_path_returns_structured_results(tmp_path: Path) -> None:
    path = tmp_path / "case.json"
    path.write_text(json.dumps({
        "schema": CASE_SCHEMA,
        "case_id": "case-1",
        "input": payload(),
    }), encoding="utf-8")
    assert run_path(path).status == "ok"
    data = payload()
    data["desk"] = [
        {"case": "c1", "time": 10},
        {"case": "c1", "time": 14},
        {"case": "c3", "time": 18},
    ]
    path.write_text(json.dumps({
        "schema": CASE_SCHEMA, "case_id": "case-1", "input": data,
    }), encoding="utf-8")
    invalid = run_path(path)
    assert invalid.status == "invalid_input"
    assert invalid.case_id == "case-1"
    assert "duplicate" in invalid.errors[0]


def test_invalid_payloads_fail_explicitly() -> None:
    unknown = payload()
    unknown["extra"] = True
    duplicate_offsets = payload()
    duplicate_offsets["offsets"] = [5, 5]
    mismatch = payload()
    mismatch["dock"] = mismatch["dock"][:2]
    boolean_time = payload()
    boolean_time["desk"][0]["time"] = True
    bad_bounds = payload()
    bad_bounds["trip_min"] = 12
    for data in (unknown, duplicate_offsets, mismatch, boolean_time, bad_bounds):
        with pytest.raises(CaseFormatError):
            run_case(case(data))
