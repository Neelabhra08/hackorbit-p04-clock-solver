"""Public JSON schema for generalized timing cases."""
from dataclasses import dataclass
from typing import Any, Mapping

from hackorbit.case_protocol import Case, CaseFormatError

from .model import CaseEvent, VanEvent

CASE_SCHEMA = "hackorbit.p04/v1"
RESULT_SCHEMA = "hackorbit.p04/result/v1"
MAX_CASES = 7
MAX_OFFSETS = 32
MAX_ABS_TIME = 1_000_000
MAX_TRIP = 3_600
PAYLOAD_FIELDS = {"offsets", "desk", "dock", "trip_min", "trip_max"}


@dataclass(frozen=True)
class RouteCase:
    case_id: str
    offsets: tuple[int, ...]
    desk: tuple[CaseEvent, ...]
    dock: tuple[VanEvent, ...]
    trip_min: int
    trip_max: int


def _mapping(value: object, path: str) -> Mapping[str, Any]:
    if not isinstance(value, dict):
        raise CaseFormatError(f"{path} must be an object")
    return value


def _fields(value: Mapping[str, Any], expected: set[str], path: str) -> None:
    if set(value) != expected:
        raise CaseFormatError(f"{path} fields must be exactly {sorted(expected)}")


def _integer(value: object, path: str, minimum: int, maximum: int) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise CaseFormatError(f"{path} must be an integer")
    if not minimum <= value <= maximum:
        raise CaseFormatError(f"{path} must be in [{minimum}, {maximum}]")
    return value


def _identifier(value: object, path: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 64:
        raise CaseFormatError(f"{path} must be a non-empty string of at most 64 chars")
    return value


def _list(value: object, path: str) -> list[Any]:
    if not isinstance(value, list):
        raise CaseFormatError(f"{path} must be an array")
    return value


def _entries(value: object, label: str, id_field: str) -> tuple[tuple[str, int], ...]:
    items = _list(value, label)
    if not 1 <= len(items) <= MAX_CASES:
        raise CaseFormatError(f"{label} must contain 1 to {MAX_CASES} events")
    result: list[tuple[str, int]] = []
    for index, item in enumerate(items):
        path = f"{label}[{index}]"
        event = _mapping(item, path)
        _fields(event, {id_field, "time"}, path)
        identifier = _identifier(event[id_field], f"{path}.{id_field}")
        time = _integer(event["time"], f"{path}.time", -MAX_ABS_TIME, MAX_ABS_TIME)
        result.append((identifier, time))
    identifiers = [identifier for identifier, _ in result]
    if len(set(identifiers)) != len(identifiers):
        raise CaseFormatError(f"{label} contains duplicate {id_field} IDs")
    return tuple(sorted(result))


def _offsets(value: object) -> tuple[int, ...]:
    items = _list(value, "offsets")
    if not 1 <= len(items) <= MAX_OFFSETS:
        raise CaseFormatError(f"offsets must contain 1 to {MAX_OFFSETS} values")
    result = [
        _integer(item, f"offsets[{index}]", 0, MAX_ABS_TIME)
        for index, item in enumerate(items)
    ]
    if len(set(result)) != len(result):
        raise CaseFormatError("offsets must be unique")
    return tuple(sorted(result))


def parse_route_case(case: Case) -> RouteCase:
    payload = case.payload
    _fields(payload, PAYLOAD_FIELDS, "input")
    desk_data = _entries(payload["desk"], "desk", "case")
    dock_data = _entries(payload["dock"], "dock", "van")
    if len(desk_data) != len(dock_data):
        raise CaseFormatError("desk and dock must have equal cardinality")
    trip_min = _integer(payload["trip_min"], "trip_min", 0, MAX_TRIP)
    trip_max = _integer(payload["trip_max"], "trip_max", 0, MAX_TRIP)
    if trip_min > trip_max:
        raise CaseFormatError("trip_min must not exceed trip_max")
    return RouteCase(
        case_id=case.case_id,
        offsets=_offsets(payload["offsets"]),
        desk=tuple(CaseEvent(identifier, time) for identifier, time in desk_data),
        dock=tuple(VanEvent(identifier, time) for identifier, time in dock_data),
        trip_min=trip_min,
        trip_max=trip_max,
    )
