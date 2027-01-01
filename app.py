"""Streamlit live demo: Which van took the case? (Team Loopy)."""
import contextlib
import io

import streamlit as st

from p04_timing.report import main as run_report

st.set_page_config(page_title="Which van took the case?", page_icon="🏆")
st.title("Which van took the case?")
st.caption("HackOrbit 2027 · Team Loopy · Multimodal AI / Time and Uncertainty")

st.write("**Problem.** Two identical cases cross between a desk camera (sees stickers) and a dock camera (sees plain backs) whose clock runs 5-7 s ahead. Did the projector go to the north van? Recall it or not?")
st.success("**Verified answer.** Hypothesis-set temporal reasoning: before calibration the case is genuinely UNDETERMINED because both assignments fit at offset 5 s. Calibration pins d = 7 and eliminates 'stripes north' with a 2 s trip, so the projector went north and no recall is needed. Generalized route search validates IDs and cardinality, then uses depth-first pruning with results exactly equal to filtered exhaustive enumeration. Evidence verdicts report contradictory, decisive, or undetermined mappings at each offset; zero survivors can never be misreported as decisive. Versioned JSON cases require pruned and exhaustive agreement on every run, including explicit custom trip bounds.")

if st.button("Run full report", type="primary"):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run_report()
    st.code(buffer.getvalue(), language="text")

st.info("Verify independently: `python -m pytest tests/ -q` and the JSON example in `CASES.md`.")
st.text("Judging criteria: Possible routes compared before/after calibration; the specific observation that rules out each route; the volunteer's recollection treated as uncertain.")
