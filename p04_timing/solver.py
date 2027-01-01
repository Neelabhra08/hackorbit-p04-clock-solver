"""Hypothesis-set solver over clock offsets and case assignments."""
from collections.abc import Iterable

from .model import ASSIGNMENTS, DOCK, TRIP_MAX, TRIP_MIN, World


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


def consistent(candidates: list[World]) -> list[World]:
    return [w for w in candidates if w.consistent]


def north_cases(candidates: list[World]) -> set[str]:
    return {w.assignment for w in consistent(candidates)}
