"""Validation for problem 04: world elimination across clock offsets."""
from p04_timing.solver import consistent, north_cases, worlds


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
