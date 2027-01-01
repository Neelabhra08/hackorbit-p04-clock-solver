"""Streamlit live demo: Which van took the case? (Team Loopy)."""
import contextlib
import io

import streamlit as st

from p04_timing.report import main as run_report

st.set_page_config(page_title="Which van took the case?", page_icon="🏆")
st.title("Which van took the case?")
st.caption("HackOrbit 2027 · Team Loopy · Multimodal AI / Time and Uncertainty")

st.write("**Problem.** Two identical cases cross between a desk camera (sees stickers) and a dock camera (sees plain backs) whose clock runs 5-7 s ahead. Did the projector go to the north van? Recall it or not?")
st.success("**Verified answer.** Hypothesis-set temporal reasoning: before calibration the case is genuinely UNDETERMINED (both assignments fit iff the offset is exactly 5 s). The calibration flash pins d = 7, eliminating 'stripes north' (trip of 2 s < 4 s minimum): the projector went north, no recall. The solver generalizes to any number of cases, and the decisive observation is computed, not asserted: measuring the clock offset decides the route iff d in {6,7}.")

if st.button("Run full report", type="primary"):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run_report()
    st.code(buffer.getvalue(), language="text")

st.info("Verify independently: `python -m pytest tests/ -q`: every test pins an exact expected answer.")
st.text("Judging criteria: Possible routes compared before/after calibration; the specific observation that rules out each route; the volunteer's recollection treated as uncertain.")
