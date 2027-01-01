"""Validation for problem 04: world elimination across clock offsets."""
from p04_timing.baseline import Grade, first_out_first_delivered, grade, trust_witness
from p04_timing.model import STAGES, CaseEvent, VanEvent
from p04_timing.solver import (
    consistent,
    decisive_offsets,
    north_cases,
    observation_verdict,
    route_worlds,
    worlds,
)


def test_both_worlds_fit_at_offset_five():
    assert len(consistent(worlds([5]))) == 2


def test_only_projector_north_at_offset_six():
    assert north_cases(worlds([6])) == {"circle"}


def test_calibration_offset_seven_eliminates_stripes_north():
    candidates = worlds([7])
    assert north_cases(candidates) == {"circle"}
    stripes = next(w for w in candidates if w.assignment == "stripes")
    assert stripes.violations == {"stripes": 2}


def test_blurred_flash_still_conclusive():
    assert north_cases(worlds([6, 7])) == {"circle"}


def test_uncalibrated_offsets_are_undetermined():
    assert north_cases(worlds([5, 6, 7])) == {"circle", "stripes"}


def test_generalized_solver_handles_three_cases():
    desk = (CaseEvent("c1", 10), CaseEvent("c2", 14), CaseEvent("c3", 18))
    dock = (VanEvent("north", 23), VanEvent("south", 26), VanEvent("west", 30))
    candidates = route_worlds([5, 6, 7], desk, dock)
    counts = {
        offset: len({w.mapping for w in candidates if w.offset == offset and w.consistent})
        for offset in (5, 6, 7)
    }
    assert counts == {5: 2, 6: 1, 7: 1}
    unique = {w.mapping for w in candidates if w.offset == 7 and w.consistent}
    assert unique == {(("north", "c1"), ("south", "c2"), ("west", "c3"))}


def test_decisive_observation_is_computed_not_asserted():
    candidates = worlds([5, 6, 7])
    outcomes = decisive_offsets(candidates, [5, 6, 7])
    assert outcomes[5] == {"circle", "stripes"}
    assert outcomes[6] == outcomes[7] == {"circle"}
    assert "clock flash" in observation_verdict(candidates, [5, 6, 7])


def grades(claim: str) -> list[Grade]:
    return [grade(claim, north_cases(worlds(offsets))) for offsets in STAGES.values()]


def test_first_out_baseline_is_certain_before_the_evidence_allows():
    assert first_out_first_delivered() == "circle"
    assert grades("circle") == [Grade.UNSUPPORTED_CERTAINTY, Grade.SUPPORTED, Grade.SUPPORTED]


def test_witness_baseline_is_contradicted_once_the_clock_is_narrowed():
    assert trust_witness() == "stripes"
    assert grades("stripes") == [Grade.UNSUPPORTED_CERTAINTY, Grade.CONTRADICTED, Grade.CONTRADICTED]
