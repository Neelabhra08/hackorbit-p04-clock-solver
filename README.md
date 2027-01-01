# HackOrbit 2027 Submission: Which van took the case?

**Team:** Team Loopy
**Track:** Multimodal AI / Time and Uncertainty
**Problem:** Two identical cases cross between a desk camera (sees stickers) and a dock camera (sees plain backs) whose clock runs 5-7 s ahead. Did the projector go to the north van? Recall it or not?

## Our answer (verified)

Hypothesis-set temporal reasoning: before calibration the case is genuinely UNDETERMINED (both assignments fit iff the offset is exactly 5 s). The calibration flash pins d = 7, eliminating 'stripes north' (trip of 2 s < 4 s minimum): the projector went north, no recall. The solver generalizes to any number of cases, and the decisive observation is computed, not asserted: measuring the clock offset decides the route iff d in {6,7}.

## Quickstart

```bash
pip install -r requirements.txt
python -m p04_timing                 # full report with reasoning trace
python -m pytest tests/ -q    # test suite: all pass
```

## 60-second verification for judges

1. Run `python -m p04_timing`: confirm the key lines: `UNDETERMINED`, `d = 7`, `went NORTH`
2. Run `python -m pytest tests/ -q`: every test pins an exact expected answer from the problem statement.
3. Compare against the judging criteria below.

## Judging criteria → where we address them

- Possible routes compared before/after calibration; the specific observation that rules out each route; the volunteer's recollection treated as uncertain.
- Executable mapping: every test in `tests/` pins an exact expected answer from the statement.

**Highlight:** Knowing when NOT to act: the system computes which observation separates the remaining routes (the clock flash) and waits for it instead of committing to a fluent story; the same solver handles any number of cases.

## Project structure

```
p04_timing/            # solution package (stdlib-only logic)
  ├── ...         # domain logic separate from reporting
tests/            # pytest suite pinning the exact expected answers
app.py            # Streamlit live demo
DEMO_SCRIPT.md    # demo video script (2-3 min)
```

## Links

- **Live demo:** https://neelabhra08.github.io/hackorbit-p04-clock-solver/
- **Demo video:** _(add YouTube link after recording: see DEMO_SCRIPT.md)_

## Design notes

- Domain logic is pure and importable; `report`/`evaluate` modules are the only I/O edge, so tests exercise logic directly.
- Scenarios and records are data modules: new cases are data changes, not logic changes.
- No unnecessary comments; naming and structure carry the meaning (see team coding rules in the main workspace `AGENTS.md`).
