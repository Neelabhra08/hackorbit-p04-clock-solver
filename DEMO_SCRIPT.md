# Demo video script — Which van took the case? (2-3 minutes)

Team Neelabhra08 · Track: Multimodal AI / Time and Uncertainty

## 0:00-0:20 — Hook
Say: "Two identical cases cross between a desk camera (sees stickers) and a dock camera (sees plain backs) whose clock runs 5-7 s ahead. Did the projector go to the north van? Recall it or not? Our system's verified answer: undetermined until calibration, then provably the projector went north — no recall needed."

## 0:20-1:00 — Run the solution
On screen, in the repo root:
```
python -m p04_timing
```
Point at these lines while they scroll: `UNDETERMINED`, `d = 7`, `went NORTH`

## 1:00-1:40 — The failure mode that matters
Say: "Knowing when NOT to act: before calibration the system refuses to recall the van and waits for the cheap decisive observation instead of committing to a fluent story."
Show the relevant section of the report output.

## 1:40-2:20 — Proof, not claims
```
python -m pytest tests/ -q
```
Say: "Every test pins an exact expected answer from the problem statement — all pass. The tests map one-to-one to the judging criteria: Possible routes compared before/after calibration; the specific observation that rules out each route; the volunteer's recollection treated as uncertain."

## 2:20-2:40 — Close
Show the README's 60-second verification section and the live demo URL.
Say: "Reproduce everything with two commands; links in the README."
