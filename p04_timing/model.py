"""Timing model: camera events, trip constraints, and candidate worlds."""
from collections.abc import Callable
from dataclasses import dataclass

DESK = {"circle": 10, "stripes": 14}
DOCK = {"north": 23, "south": 26}
TRIP_MIN = 4
TRIP_MAX = 11
OFFSET_CANDIDATES = (5, 6, 7)
FLASH_A = 60
FLASH_B = 67
WITNESS_CLAIM = "stripes"
STAGES: dict[str, tuple[int, ...]] = {
    "uncalibrated": OFFSET_CANDIDATES,
    "blurred flash": (6, 7),
    "calibrated": (FLASH_B - FLASH_A,),
}

Trips = dict[str, int]
TripFn = Callable[[int, int], Trips]


def circle_north(north_a: int, south_a: int) -> Trips:
    return {"circle": north_a - DESK["circle"], "stripes": south_a - DESK["stripes"]}


def stripes_north(north_a: int, south_a: int) -> Trips:
    return {"stripes": north_a - DESK["stripes"], "circle": south_a - DESK["circle"]}


ASSIGNMENTS: dict[str, TripFn] = {"circle": circle_north, "stripes": stripes_north}

LABELS = {
    "circle": "circle->north (projector north)",
    "stripes": "stripes->north (mixer north)",
}


@dataclass(frozen=True)
class World:
    offset: int
    assignment: str
    trips: Trips
    violations: Trips

    @property
    def consistent(self) -> bool:
        return not self.violations


@dataclass(frozen=True)
class CaseEvent:
    case: str
    time: int


@dataclass(frozen=True)
class VanEvent:
    van: str
    time: int


@dataclass(frozen=True)
class RouteWorld:
    """One hypothesis in the generalized N-case solver."""

    offset: int
    mapping: tuple[tuple[str, str], ...]
    trips: Trips
    violations: Trips

    @property
    def consistent(self) -> bool:
        return not self.violations
