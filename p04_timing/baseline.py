"""Single-story baselines: answer from one cue without testing it against timing."""
from enum import Enum

from .model import DESK, WITNESS_CLAIM


class Grade(Enum):
    SUPPORTED = "supported"
    UNSUPPORTED_CERTAINTY = "unsupported certainty"
    CONTRADICTED = "contradicted"


def first_out_first_delivered() -> str:
    return min(DESK, key=lambda case: DESK[case])


def trust_witness() -> str:
    return WITNESS_CLAIM


def grade(claimed_north: str, possible_north: set[str]) -> Grade:
    if claimed_north not in possible_north:
        return Grade.CONTRADICTED
    if len(possible_north) > 1:
        return Grade.UNSUPPORTED_CERTAINTY
    return Grade.SUPPORTED


BASELINES = {
    "first out, first delivered": first_out_first_delivered,
    "trust the witness": trust_witness,
}
