"""Validated exhaustive and pruned search for generalized case-to-van routes."""
from collections.abc import Iterable
from itertools import permutations

from .model import TRIP_MAX, TRIP_MIN, CaseEvent, RouteWorld, VanEvent


def _ensure_unique(values: list[str], label: str) -> None:
    seen: set[str] = set()
    for value in values:
        if value in seen:
            raise ValueError(f"duplicate {label} id {value!r}")
        seen.add(value)


def _route_inputs(
    desk: tuple[CaseEvent, ...],
    dock: tuple[VanEvent, ...],
) -> tuple[tuple[str, ...], tuple[str, ...], dict[str, int], dict[str, int]]:
    cases = [event.case for event in desk]
    vans = [event.van for event in dock]
    _ensure_unique(cases, "case")
    _ensure_unique(vans, "van")
    if len(cases) != len(vans):
        raise ValueError(
            f"case/van cardinality mismatch: {len(cases)} cases, {len(vans)} vans"
        )
    desk_times = {event.case: event.time for event in desk}
    dock_times = {event.van: event.time for event in dock}
    return tuple(cases), tuple(vans), desk_times, dock_times


def _validate_trip_bounds(trip_min: int, trip_max: int) -> None:
    if (
        not isinstance(trip_min, int)
        or not isinstance(trip_max, int)
        or isinstance(trip_min, bool)
        or isinstance(trip_max, bool)
    ):
        raise ValueError("trip bounds must be integers")
    if not 0 <= trip_min <= trip_max:
        raise ValueError("trip bounds must satisfy 0 <= trip_min <= trip_max")


def route_worlds(
    offsets: Iterable[int],
    desk: tuple[CaseEvent, ...],
    dock: tuple[VanEvent, ...],
    *,
    trip_min: int = TRIP_MIN,
    trip_max: int = TRIP_MAX,
) -> list[RouteWorld]:
    """Enumerate every bijection before applying the trip constraints."""
    _validate_trip_bounds(trip_min, trip_max)
    result: list[RouteWorld] = []
    cases, vans, desk_times, dock_times = _route_inputs(desk, dock)
    for offset in offsets:
        for perm in permutations(cases):
            mapping = tuple(zip(vans, perm))
            trips = {
                case: dock_times[van] - offset - desk_times[case]
                for van, case in mapping
            }
            violations = {
                case: trip
                for case, trip in trips.items()
                if not trip_min <= trip <= trip_max
            }
            result.append(
                RouteWorld(
                    offset=offset,
                    mapping=mapping,
                    trips=trips,
                    violations=violations,
                )
            )
    return result


def consistent_route_worlds(
    offsets: Iterable[int],
    desk: tuple[CaseEvent, ...],
    dock: tuple[VanEvent, ...],
    *,
    trip_min: int = TRIP_MIN,
    trip_max: int = TRIP_MAX,
) -> list[RouteWorld]:
    """Enumerate viable bijections, pruning each invalid trip immediately."""
    _validate_trip_bounds(trip_min, trip_max)
    result: list[RouteWorld] = []
    cases, vans, desk_times, dock_times = _route_inputs(desk, dock)
    for offset in offsets:
        mapping: list[tuple[str, str]] = []
        used: set[str] = set()
        trips: dict[str, int] = {}

        def search(index: int) -> None:
            if index == len(vans):
                result.append(
                    RouteWorld(
                        offset=offset,
                        mapping=tuple(mapping),
                        trips=dict(trips),
                        violations={},
                    )
                )
                return
            van = vans[index]
            for case in cases:
                if case in used:
                    continue
                trip = dock_times[van] - offset - desk_times[case]
                if not trip_min <= trip <= trip_max:
                    continue
                mapping.append((van, case))
                used.add(case)
                trips[case] = trip
                search(index + 1)
                trips.pop(case)
                used.remove(case)
                mapping.pop()

        search(0)
    return result
