"""Hypothesis-set solver over clock offsets and case assignments."""
from collections.abc import Iterable
from itertools import permutations

from .model import (
    ASSIGNMENTS,
    DOCK,
    TRIP_MAX,
    TRIP_MIN,
    CaseEvent,
    RouteWorld,
    VanEvent,
    World,
)


def worlds(offsets: Iterable[int]) -> list[World]:
    result: list[World] = []
    for offset in offsets:
        north_a = DOCK["north"] - offset
        south_a = DOCK["south"] - offset
        for assignment, trips_fn in ASSIGNMENTS.items():
            trips = trips_fn(north_a, south_a)
            violations = {case: t for case, t in trips.items() if not TRIP_MIN <= t <= TRIP_MAX}
            result.append(World(offset=offset, assignment=assignment, trips=trips, violations=violations))
    return result


def route_worlds(
    offsets: Iterable[int],
    desk: tuple[CaseEvent, ...],
    dock: tuple[VanEvent, ...],
) -> list[RouteWorld]:
    """Generalized solver: any number of cases, every bijection of cases to vans."""
    result: list[RouteWorld] = []
    desk_times = {event.case: event.time for event in desk}
    dock_times = {event.van: event.time for event in dock}
    cases = [event.case for event in desk]
    vans = [event.van for event in dock]
    for offset in offsets:
        for perm in permutations(cases):
            mapping = tuple(zip(vans, perm))
            trips = {case: dock_times[van] - offset - desk_times[case] for van, case in mapping}
            violations = {case: t for case, t in trips.items() if not TRIP_MIN <= t <= TRIP_MAX}
            result.append(RouteWorld(offset=offset, mapping=mapping, trips=trips, violations=violations))
    return result


def consistent(candidates: list[World]) -> list[World]:
    return [w for w in candidates if w.consistent]


def north_cases(candidates: list[World]) -> set[str]:
    return {w.assignment for w in consistent(candidates)}


def decisive_offsets(candidates: list[World], possible_offsets: Iterable[int]) -> dict[int, set[str]]:
    """For each candidate offset, the north cases still consistent with it."""
    outcomes: dict[int, set[str]] = {}
    for offset in possible_offsets:
        at = [w for w in candidates if w.offset == offset and w.consistent]
        outcomes[offset] = {w.assignment for w in at}
    return outcomes


def observation_verdict(candidates: list[World], possible_offsets: Iterable[int]) -> str:
    """Compute which observation separates the remaining routes, instead of asserting it."""
    outcomes = decisive_offsets(candidates, possible_offsets)
    decisive = sorted(offset for offset, cases in outcomes.items() if len(cases) == 1)
    open_offsets = sorted(offset for offset, cases in outcomes.items() if len(cases) > 1)
    if open_offsets:
        return (
            f"computed: measuring the clock offset decides the route iff d in {decisive}; "
            f"d in {open_offsets} leaves multiple routes open -> the decisive observation is the clock flash"
        )
    return f"computed: any offset measurement decides the route (decisive d in {decisive})"
