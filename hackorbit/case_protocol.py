"""Strict versioned JSON envelopes shared by problem case runners."""
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

MAX_CASE_BYTES = 1_000_000
ENVELOPE_FIELDS = {"schema", "case_id", "input"}


class CaseFormatError(ValueError):
    """An input case does not conform to its public schema envelope."""


@dataclass(frozen=True)
class Case:
    schema: str
    case_id: str
    payload: Mapping[str, Any]


@dataclass(frozen=True)
class CaseResult:
    schema: str
    case_id: str
    answer: Mapping[str, Any]
    status: str = "ok"
    evidence: tuple[Mapping[str, Any], ...] = ()
    errors: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "case_id": self.case_id,
            "status": self.status,
            "answer": dict(self.answer),
            "evidence": [dict(item) for item in self.evidence],
            "errors": list(self.errors),
        }


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise CaseFormatError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise CaseFormatError(f"non-finite JSON number {value!r} is not allowed")


def parse_case(text: str, expected_schema: str) -> Case:
    if len(text.encode("utf-8")) > MAX_CASE_BYTES:
        raise CaseFormatError("case file exceeds the 1000000-byte limit")
    try:
        data = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except json.JSONDecodeError as error:
        raise CaseFormatError(f"invalid JSON: {error.msg}") from error
    except RecursionError as error:
        raise CaseFormatError("JSON nesting is too deep") from error
    if not isinstance(data, dict):
        raise CaseFormatError("case envelope must be a JSON object")
    if set(data) != ENVELOPE_FIELDS:
        raise CaseFormatError(
            f"case envelope fields must be exactly {sorted(ENVELOPE_FIELDS)}"
        )
    if data["schema"] != expected_schema:
        raise CaseFormatError(
            f"expected schema {expected_schema!r}, got {data['schema']!r}"
        )
    case_id = data["case_id"]
    if not isinstance(case_id, str) or not case_id.strip():
        raise CaseFormatError("case_id must be a non-empty string")
    payload = data["input"]
    if not isinstance(payload, dict):
        raise CaseFormatError("input must be a JSON object")
    return Case(schema=expected_schema, case_id=case_id, payload=payload)


def load_case(path: Path, expected_schema: str) -> Case:
    if path.stat().st_size > MAX_CASE_BYTES:
        raise CaseFormatError("case file exceeds the 1000000-byte limit")
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise CaseFormatError("case file must be UTF-8") from error
    return parse_case(text, expected_schema)


def invalid_result(schema: str, case_id: str, error: object) -> CaseResult:
    return CaseResult(
        schema=schema,
        case_id=case_id,
        status="invalid_input",
        answer={},
        errors=(str(error),),
    )


def result_json(result: CaseResult) -> str:
    return json.dumps(
        result.to_dict(),
        ensure_ascii=False,
        allow_nan=False,
        indent=2,
        sort_keys=True,
    ) + "\n"
