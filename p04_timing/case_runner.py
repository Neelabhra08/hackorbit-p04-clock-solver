"""Execute and independently cross-check public timing cases."""
from pathlib import Path
from typing import Any

from hackorbit.case_protocol import (
    Case,
    CaseResult,
    invalid_result,
    load_case,
)

from .case_schema import RESULT_SCHEMA, RouteCase, parse_route_case
from .evidence import evidence_verdict
from .model import RouteWorld
from .routes import consistent_route_worlds, route_worlds


def _world_key(world: RouteWorld) -> tuple[int, tuple[tuple[str, str], ...]]:
    return world.offset, world.mapping


def _mapping_json(world: RouteWorld) -> list[dict[str, Any]]:
    return [
        {"van": van, "case": case, "trip": world.trips[case]}
        for van, case in world.mapping
    ]


def _solve(parsed: RouteCase) -> CaseResult:
    arguments = {
        "desk": parsed.desk,
        "dock": parsed.dock,
        "trip_min": parsed.trip_min,
        "trip_max": parsed.trip_max,
    }
    exhaustive = route_worlds(parsed.offsets, **arguments)
    expected = sorted(
        (world for world in exhaustive if world.consistent),
        key=_world_key,
    )
    pruned = sorted(
        consistent_route_worlds(parsed.offsets, **arguments),
        key=_world_key,
    )
    if pruned != expected:
        raise RuntimeError("pruned and exhaustive route results differ")
    offsets = []
    for offset in parsed.offsets:
        retained = [world for world in pruned if world.offset == offset]
        total = sum(world.offset == offset for world in exhaustive)
        verdict = evidence_verdict(exhaustive, offset)
        offsets.append({
            "offset": offset,
            "status": verdict.status,
            "consistent_mapping_count": len(retained),
            "rejected_world_count": total - len(retained),
            "mappings": [_mapping_json(world) for world in retained],
        })
    return CaseResult(
        schema=RESULT_SCHEMA,
        case_id=parsed.case_id,
        answer={
            "trip_min": parsed.trip_min,
            "trip_max": parsed.trip_max,
            "consistent_world_count": len(pruned),
            "offsets": offsets,
        },
        evidence=({
            "pruned_matches_exhaustive": True,
            "exhaustive_world_count": len(exhaustive),
        },),
    )


def run_case(case: Case) -> CaseResult:
    return _solve(parse_route_case(case))


def run_path(path: Path) -> CaseResult:
    case_id = "unknown"
    try:
        case = load_case(path, "hackorbit.p04/v1")
        case_id = case.case_id
        return run_case(case)
    except (OSError, ValueError) as error:
        return invalid_result(RESULT_SCHEMA, case_id, error)
