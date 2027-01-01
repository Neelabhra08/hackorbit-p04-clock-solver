/* Interactive clock solver — JS port of hackorbit/p04_timing/solver.py */
const DESK = { circle: 10, stripes: 14 };
const DOCK = { north: 23, south: 26 };
const TRIP_MIN = 4, TRIP_MAX = 11;
const LABELS = { circle: "circle -> north (projector north)", stripes: "stripes -> north (mixer north)" };

function tripsFor(assignment, d) {
  const northA = DOCK.north - d, southA = DOCK.south - d;
  if (assignment === "circle") {
    return { circle: northA - DESK.circle, stripes: southA - DESK.stripes };
  }
  return { stripes: northA - DESK.stripes, circle: southA - DESK.circle };
}

function worlds(offsets) {
  const out = [];
  for (const d of offsets) {
    for (const a of ["circle", "stripes"]) {
      const trips = tripsFor(a, d);
      const violations = {};
      for (const c in trips) {
        if (trips[c] < TRIP_MIN || trips[c] > TRIP_MAX) violations[c] = trips[c];
      }
      out.push({ d: d, a: a, trips: trips, violations: violations });
    }
  }
  return out;
}

function render(offsets, note) {
  const list = worlds(offsets);
  let html = "<table><tr><th>Offset d</th><th>World</th><th>Trip times (s)</th><th>Status</th></tr>";
  const northCases = new Set();
  for (const w of list) {
    const bad = Object.keys(w.violations).length > 0;
    if (!bad) northCases.add(w.a);
    const trips = Object.keys(w.trips).map(c => c + ": " + w.trips[c]).join(", ");
    const status = bad ? "VIOLATED " + JSON.stringify(w.violations) : "consistent";
    html += "<tr class=\"" + (bad ? "bad" : "ok") + "\"><td>" + w.d + "</td><td>" + LABELS[w.a] +
      "</td><td>" + trips + "</td><td>" + status + "</td></tr>";
  }
  html += "</table>";
  const cases = Array.from(northCases);
  let verdict, cls;
  if (cases.length > 1) {
    verdict = "UNDETERMINED — both stories fit the same stills. Do NOT recall the van; wait for the cheap calibration observation.";
    cls = "warn";
  } else if (cases[0] === "circle") {
    verdict = "CONCLUSIVE — the CIRCLE case (projector) went NORTH. No recall needed: the north van carries what the north venue needs.";
    cls = "good";
  } else {
    verdict = "CONCLUSIVE — the striped case (mixer) went north.";
    cls = "warn";
  }
  document.getElementById("demo-output").innerHTML = html +
    "<div class=\"verdict " + cls + "\">" + verdict + "</div>" +
    "<p class=\"muted\">" + note + "</p>";
  document.querySelectorAll("#interactive button").forEach(b => b.classList.remove("active"));
}

document.addEventListener("DOMContentLoaded", () => {
  const scenarios = {
    all: [[5, 6, 7], "Uncalibrated: offset unknown in {5,6,7}. Both assignments fit iff d = 5 (trips of exactly 4 s and 11 s — the boundaries)."],
    five: [[5], "d = 5: both worlds consistent — the volunteer's 'stripes went north' is exactly this world. Soft evidence, never decisive."],
    six: [[6], "d = 6: 'stripes north' needs a 3 s trip (< 4 s minimum) — eliminated."],
    calibrated: [[7], "Calibration flash: same flash at 16:03:00 (A) and 16:03:07 (B) pins d = 7. 'Stripes north' needs 2 s — impossible. Timing overrides the volunteer."],
    blurred: [[6, 7], "Blurred flash: offset only narrowed to {6,7} — still conclusive, because World 2 needs d = 5 exactly."]
  };
  document.querySelectorAll("#interactive button").forEach(btn => {
    btn.addEventListener("click", () => {
      const s = scenarios[btn.dataset.scenario];
      render(s[0], s[1]);
      document.querySelectorAll("#interactive button").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
    });
  });
  render([5, 6, 7], scenarios.all[1]);
  document.querySelector("#interactive button").classList.add("active");
});
