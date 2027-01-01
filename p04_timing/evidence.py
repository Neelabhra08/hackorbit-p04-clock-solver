"""Evidence summaries for generalized route hypotheses."""
from collections.abc import Iterable
from dataclasses import dataclass

from .model import RouteWorld

RouteMapping = tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class EvidenceVerdict:
    status: str
    mappings: frozenset[RouteMapping]


def _mappings_at(
    candidates: Iterable[RouteWorld], offset: int
) -> frozenset[RouteMapping]:
    return frozenset(
        candidate.mapping
        for candidate in candidates
        if candidate.offset == offset and candidate.consistent
    )


def evidence_verdict(
    candidates: Iterable[RouteWorld], offset: int
) -> EvidenceVerdict:
    mappings = _mappings_at(candidates, offset)
    if not mappings:
        status = "contradictory"
    elif len(mappings) == 1:
        status = "decisive"
    else:
        status = "undetermined"
    return EvidenceVerdict(status=status, mappings=mappings)


def decisive_mappings(
    candidates: Iterable[RouteWorld], possible_offsets: Iterable[int]
) -> dict[int, set[RouteMapping]]:
    """Return the consistent case-to-van mappings retained at each offset."""
    retained = tuple(candidates)
    return {
        offset: set(_mappings_at(retained, offset))
        for offset in possible_offsets
    }
