# Public JSON cases: Which van took the case?

```bash
python -m p04_timing --input cases/p04_timing/holdout-custom-bounds.json
```


Run commands from the workspace root. The Python CLI is the authoritative
new-case interface; GitHub Pages does not execute Python.

## Shared envelope and errors

Every case file has exactly three top-level fields:

- `schema`: the problem schema and version, such as `hackorbit.p04/v1`.
- `case_id`: a non-empty string copied to the result.
- `input`: the problem-specific object documented below.

Inputs are UTF-8 JSON, at most 1,000,000 bytes. Duplicate keys, non-finite
numbers, unknown fields, wrong types, and invalid references are rejected.
A valid answer can still be `undetermined` or `contradictory`; that is not an
input error.

Results contain `schema`, `case_id`, `status`, `answer`, `evidence`, and
`errors`. Invalid input returns `status: "invalid_input"` and CLI exit code 2.
Valid execution returns `status: "ok"` and exit code 0. Invalid input never
falls back to a built-in scenario.

## Problem schema and limits

### P04 Timing: `hackorbit.p04/v1`

Required input: `offsets`, `desk`, `dock`, `trip_min`, and `trip_max`. Desk
entries contain `case` and `time`; dock entries contain `van` and `time`.

The schema supports 1 to 7 cases/vans and 1 to 32 unique offsets. Every result
requires exact agreement between pruned search and filtered exhaustive search.


## Verify

```bash
python -m pytest tests/ -q
python -m p04_timing --input cases/p04_timing/holdout-custom-bounds.json
```
