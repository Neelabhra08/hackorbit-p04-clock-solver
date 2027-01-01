"""Generalized route-search equivalence, validation, and evidence verdicts."""
import pytest

from p04_timing.evidence import decisive_mappings, evidence_verdict
from p04_timing.model import CaseEvent, VanEvent
from p04_timing.solver import consistent_route_worlds, route_worlds


def three_case_events() -> tuple[tuple[CaseEvent, ...], tuple[VanEvent, ...]]:
    desk = (CaseEvent("c1", 10), CaseEvent("c2", 14), CaseEvent("c3", 18))
    dock = (
        VanEvent("north", 23),
        VanEvent("south", 26),
        VanEvent("west", 30),
    )
    return desk, dock


def test_generalized_solver_handles_three_cases() -> None:
    desk, dock = three_case_events()
    candidates = route_worlds([5, 6, 7], desk, dock)
    counts = {
        offset: len(
            {
                world.mapping
                for world in candidates
                if world.offset == offset and world.consistent
            }
        )
        for offset in (5, 6, 7)
    }
    assert counts == {5: 2, 6: 1, 7: 1}
    unique = {
        world.mapping
        for world in candidates
        if world.offset == 7 and world.consistent
    }
    assert unique == {(("north", "c1"), ("south", "c2"), ("west", "c3"))}


def test_pruned_solver_exactly_matches_filtered_exhaustive_search() -> None:
    desk, dock = three_case_events()
    offsets = [5, 6, 7, 20]
    exhaustive = route_worlds(offsets, desk, dock)
    expected = [world for world in exhaustive if world.consistent]
    assert consistent_route_worlds(offsets, desk, dock) == expected


def test_route_solvers_reject_duplicate_case_ids() -> None:
    desk = (CaseEvent("c1", 10), CaseEvent("c1", 14))
    dock = (VanEvent("north", 23), VanEvent("south", 26))
    for solve in (route_worlds, consistent_route_worlds):
        with pytest.raises(ValueError, match="duplicate case id 'c1'"):
            solve([5], desk, dock)


def test_route_solvers_reject_duplicate_van_ids() -> None:
    desk = (CaseEvent("c1", 10), CaseEvent("c2", 14))
    dock = (VanEvent("north", 23), VanEvent("north", 26))
    for solve in (route_worlds, consistent_route_worlds):
        with pytest.raises(ValueError, match="duplicate van id 'north'"):
            solve([5], desk, dock)


def test_route_solvers_reject_cardinality_mismatch() -> None:
    desk = (CaseEvent("c1", 10), CaseEvent("c2", 14))
    dock = (VanEvent("north", 23),)
    for solve in (route_worlds, consistent_route_worlds):
        with pytest.raises(ValueError, match="case/van cardinality mismatch"):
            solve([5], desk, dock)


def test_generalized_evidence_verdicts_cover_all_statuses() -> None:
    desk, dock = three_case_events()
    candidates = route_worlds([5, 6, 7, 20], desk, dock)
    assert evidence_verdict(candidates, 5).status == "undetermined"
    assert evidence_verdict(candidates, 6).status == "decisive"
    assert evidence_verdict(candidates, 7).status == "decisive"
    contradictory = evidence_verdict(candidates, 20)
    assert contradictory.status == "contradictory"
    assert contradictory.mappings == frozenset()

    retained = decisive_mappings(candidates, [5, 6, 7, 20])
    counts = {offset: len(mappings) for offset, mappings in retained.items()}
    assert counts == {5: 2, 6: 1, 7: 1, 20: 0}
    assert retained[7] == {
        (("north", "c1"), ("south", "c2"), ("west", "c3"))
    }
