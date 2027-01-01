"""Hypothesis-set solver over clock offsets and case assignments."""
from collections.abc import Iterable

from .model import ASSIGNMENTS, DOCK, TRIP_MAX, TRIP_MIN, World
from .routes import consistent_route_worlds, route_worlds

__all__ = [
    "consistent",
    "consistent_route_worlds",
    "decisive_offsets",
    "north_cases",
    "observation_verdict",
    "route_worlds",
    "worlds",
]


def worlds(offsets: Iterable[int]) -> list[World]:
    result: list[World] = []
    for offset in offsets:
        north_a = DOCK["north"] - offset
        south_a = DOCK["south"] - offset
        for assignment, trips_fn in ASSIGNMENTS.items():
            trips = trips_fn(north_a, south_a)
            violations = {
                case: trip
                for case, trip in trips.items()
                if not TRIP_MIN <= trip <= TRIP_MAX
            }
            result.append(
                World(
                    offset=offset,
                    assignment=assignment,
                    trips=trips,
                    violations=violations,
                )
            )
    return result


def consistent(candidates: list[World]) -> list[World]:
    return [world for world in candidates if world.consistent]


def north_cases(candidates: list[World]) -> set[str]:
    return {world.assignment for world in consistent(candidates)}


def decisive_offsets(
    candidates: list[World], possible_offsets: Iterable[int]
) -> dict[int, set[str]]:
    """For each candidate offset, return the north cases still consistent with it."""
    outcomes: dict[int, set[str]] = {}
    for offset in possible_offsets:
        at = [
            world
            for world in candidates
            if world.offset == offset and world.consistent
        ]
        outcomes[offset] = {world.assignment for world in at}
    return outcomes


def observation_verdict(
    candidates: list[World], possible_offsets: Iterable[int]
) -> str:
    """Compute which observation separates the remaining routes."""
    outcomes = decisive_offsets(candidates, possible_offsets)
    if not outcomes:
        return "computed: no candidate offsets; route remains undetermined"
    decisive = sorted(
        offset for offset, cases in outcomes.items() if len(cases) == 1
    )
    open_offsets = sorted(
        offset for offset, cases in outcomes.items() if len(cases) > 1
    )
    contradictory = sorted(
        offset for offset, cases in outcomes.items() if not cases
    )
    if contradictory:
        return (
            f"computed: contradictory evidence for d in {contradictory}; "
            f"decisive d in {decisive}; undetermined d in {open_offsets} "
            "-> observe the clock flash"
        )
    if open_offsets:
        return (
            f"computed: measuring the clock offset decides the route iff d in {decisive}; "
            f"d in {open_offsets} leaves multiple routes open -> the decisive "
            "observation is the clock flash"
        )
    return f"computed: any offset measurement decides the route (decisive d in {decisive})"
