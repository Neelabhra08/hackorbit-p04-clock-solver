"""Seeded differential tests for new generalized timing cases."""
import random

from p04_timing.model import CaseEvent, RouteWorld, VanEvent
from p04_timing.routes import consistent_route_worlds, route_worlds


def world_key(world: RouteWorld) -> tuple[object, ...]:
    return world.offset, world.mapping


def test_seeded_new_cases_match_filtered_exhaustive_search() -> None:
    random_source = random.Random(19)
    for _ in range(25):
        size = random_source.randint(1, 4)
        desk = tuple(
            CaseEvent(f"c{index}", random_source.randint(0, 30))
            for index in range(size)
        )
        dock = tuple(
            VanEvent(f"v{index}", random_source.randint(20, 60))
            for index in range(size)
        )
        offsets = tuple(sorted(random_source.sample(range(15), 3)))
        trip_min = random_source.randint(0, 6)
        trip_max = random_source.randint(trip_min, 18)
        exhaustive = route_worlds(
            offsets, desk, dock, trip_min=trip_min, trip_max=trip_max,
        )
        expected = sorted(
            (world for world in exhaustive if world.consistent), key=world_key,
        )
        actual = sorted(
            consistent_route_worlds(
                offsets, desk, dock, trip_min=trip_min, trip_max=trip_max,
            ),
            key=world_key,
        )
        assert actual == expected
