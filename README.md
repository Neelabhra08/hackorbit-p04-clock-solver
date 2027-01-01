# HackOrbit 2027 Submission: Which van took the case?

**Team:** Team Loopy
**Track:** Multimodal AI / Time and Uncertainty
**Problem:** Two identical cases cross between a desk camera (sees stickers) and a dock camera (sees plain backs) whose clock runs 5-7 s ahead. Did the projector go to the north van? Recall it or not?

## Verified answer

Hypothesis-set temporal reasoning: before calibration the case is genuinely UNDETERMINED because both assignments fit at offset 5 s. Calibration pins d = 7 and eliminates 'stripes north' with a 2 s trip, so the projector went north and no recall is needed. Generalized route search validates IDs and cardinality, then uses depth-first pruning with results exactly equal to filtered exhaustive enumeration. Evidence verdicts report contradictory, decisive, or undetermined mappings at each offset; zero survivors can never be misreported as decisive. Versioned JSON cases require pruned and exhaustive agreement on every run, including explicit custom trip bounds.

## Run and verify

```bash
pip install -r requirements.txt
python -m p04_timing
python -m pytest tests/ -q
```

Expected report markers: `UNDETERMINED`, `d = 7`, `went NORTH`, `evidence status`.
Tests pin exact statement answers and independent holdout/differential results.
See `CASES.md` for public JSON input, examples, and supported limits.

## Judging criteria

- Possible routes compared before/after calibration; the specific observation that rules out each route; the volunteer's recollection treated as uncertain.

**Highlight:** The system computes both the observation that separates routes and the strength of the remaining evidence, while the pruned N-case solver preserves the exhaustive answer set.

## Required links

- **Repository:** https://github.com/Neelabhra08/hackorbit-p04-clock-solver
- **Live project:** https://neelabhra08.github.io/hackorbit-p04-clock-solver/
- **Demo video:** https://drive.google.com/file/d/1MWK-_e9a5A8FlowKnWsCJV16aQ5lQf5I/view
