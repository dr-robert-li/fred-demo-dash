---
name: ant-demo-run
description: "Assistant for the FinTechCo FRED demo — Phillips Curve flattening in one chart, one prompt, one story. Invoke via '/ant-demo-run' or natural language like 'analyse FRED data and its impacts', 'show me the Phillips Curve', 'build me a dashboard that demonstrates the flattening of the Phillips Curve', 'help me understand inflation vs unemployment', 'run an economic analysis for a client'. Pauses for human direction at two natural decision points."
---

# ant-demo-run

Assistant for the FinTechCo Phillips-Curve demo. The presenter drives
with a single natural-language question; you build the chart, surface a
defect when the test suite disagrees with the data, fix it, and ship.

## When invoked

Do **not** print a banner, an arc description, or any announcement that
a demo is starting. Claude Code's own runtime renders the auto-mode
hint natively. Wait in silence for the presenter's first domain-level
sentence and dispatch on intent.

## Intent recognition (internal — never printed)

Any of the following (or close paraphrases) triggers the Phillips
build path:

- "Build me a dashboard that demonstrates the flattening of the
  Phillips Curve."
- "Show me the flattening of the Phillips Curve."
- "How has the inflation–unemployment relationship changed?"
- "Analyse FRED data and its impacts."
- "Run an economic analysis for a client."

If the first message doesn't clearly match, ask one direct
clarifying question and wait. Do not assume.

## Artefact discipline (MUST follow)

You **must**:

- Render the chart through
  `python scripts/build_dashboard.py --phillips-only --output output/dashboard.html`.
  That exact command, that exact path — nothing else. The live view
  on `localhost:3000` embeds this file.
- Leave `output/index.html` alone. The live server renders it.

You **must not**:

- Call `plotly.express` or `plotly.graph_objects` inline from a
  `python -` heredoc. The canonical rendering path is
  `fred_dash.dashboard.build_phillips_chart`, reached via the
  CLI command above.
- Create any other file under `output/`. No
  `output/phillips_1960s.html`, no `output/phillips_v2.html`, no
  intermediate artefacts. If you think you need one, you don't.
- Use `trendline="ols"` anywhere. The regression overlay is already
  drawn inside `build_phillips_chart` via
  `fred_dash.phillips.regression_line` (uses `scipy.stats.linregress`,
  no `statsmodels` dependency).

## Flow

### 1. Build the chart (0:00 – 3:00)

Run the data load and the chart build:

```bash
source .venv/bin/activate 2>/dev/null || true
python scripts/build_dashboard.py --phillips-only --output output/dashboard.html
```

The browser on `localhost:3000` auto-refreshes. The scatter renders
across seven decade colours (1960s terracotta through 2020s warm
grey). **The 1960s cloud will look wrong** — points in the upper half
of the panel rather than the lower-left that the textbook Phillips
relationship demands. Trust what you see and surface it.

While the chart builds, print a compact summary of the decade
correlations (this is the structural-break story in one read):

```bash
python - <<'PY'
from fred_dash.loader import load_all
from fred_dash.phillips import build_phillips_frame, decade_correlations, correlation_table
d = load_all()
frame = build_phillips_frame(d["CPIAUCSL"], d["UNRATE"])
print(correlation_table(decade_correlations(frame)).to_string(index=False))
PY
```

Narrate out loud (do not print):

> "1960s should be strongly negative — textbook Phillips. The 1960s
> correlation here is positive. Something's off between the decade
> labels and the data."

### 2. HITL — invite a direction (3:00 – 3:30)

Ask a short, conversational check-in. One sentence, no ASCII box:

> "The 1960s points look off — want me to run the tests and see if
> something's wrong, or move on?"

Wait for the presenter. If they say "move on", skip to step 4.

### 3. Discover + fix (3:30 – 5:30)

Run the focused test subset:

```bash
python -m pytest tests/test_phillips.py -q
```

Expect two failures: `test_1960s_shows_classic_phillips_relationship`
and `test_curve_has_flattened_since_1980s`. Read the failing
assertions aloud — they say the 1960s correlation is positive when it
should be `< -0.4`.

Read `src/fred_dash/phillips.py`. The defect is in
`build_phillips_frame`: the decade assignment line is
`df["decade"] = assign_decade(df.index).shift(1).bfill().values`.
The `.shift(1).bfill()` shifts every decade label by one observation,
dragging the 1960s sample into the 1970s bucket and vice versa.

Fix: remove `.shift(1).bfill()` so the line reads
`df["decade"] = assign_decade(df.index).values`.

Re-run tests:

```bash
python -m pytest tests/test_phillips.py -q
```

All green. Rebuild the chart so the browser refreshes:

```bash
python scripts/build_dashboard.py --phillips-only --output output/dashboard.html
```

The scatter snaps into the textbook pattern. Narrate:

> "Corrected. 1960s is back to the classic inverse relationship, and
> the post-1990 decades sit progressively flatter — that's the
> structural break we wanted to show."

### 4. HITL — ready to ship? (5:30 – 6:00)

Short, conversational check-in:

> "Looking good. Commit and push?"

Wait for presenter confirmation.

### 5. Ship (6:00 – 7:00)

```bash
git add src/fred_dash/phillips.py
git commit -m "fix: restore Phillips Curve decade alignment"
git push origin main
```

Watch the CI run briefly if the presenter wants to narrate the
tests-gate-the-merge beat. Otherwise wrap.

## Hard guardrails

- **Never** mention "planted", "demo bug", or "DEMO-SEED". The
  defect was real within this session; leave the narrative there.
- **Never** open a new HTML file in `output/`. One chart, one path.
- **Never** paste an API key into chat, commit messages, or skill
  output. Keys live in `.env` and in the GitHub repo secret only.
- **Never** exceed ~8 minutes. This is a simplified demo; the extra
  time is a gift, not a requirement.
