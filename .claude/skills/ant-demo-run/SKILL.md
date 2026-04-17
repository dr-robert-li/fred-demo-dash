---
name: ant-demo-run
description: "Narrated 15-minute Anthropic Applied AI Architect demo on fred-demo-dash. Driven by three presenter prompts — Phillips-Curve flattening, Fed-policy vs volatility, and a dashboard build — plus a mid-flow bug fix and a CodeQL + claude -p auto-PR. Four HITL approval gates. Phrase triggers: 'run the ant-demo', 'start the FRED demo', 'kick off the applied AI demo'."
---

# ant-demo-run — 15-Minute Narrated FRED Demo

Live, narrated end-to-end workflow for the Anthropic Applied AI Architect
presentation. The demo is **driven by three presenter prompts** typed into
Claude Code during the session, plus four explicit human-in-the-loop approval
gates. Hard cap: **15 minutes**. Offramps at every phase boundary.

The three presenter prompts are the anchor of the narrative — they must be
typed verbatim (or very close) because they map to the Anthropic reference
demo motivations:

- **Prompt A** — "Demonstrate the 'flattening of the Phillips Curve'."
- **Prompt B** — "How do Federal Reserve policy changes historically impact
  market volatility, and can we quantify these relationships?"
- **Prompt C** — "Can you build me a dashboard that shows these modelled
  features?"

Everything else in this skill is scaffolding around the presenter typing
those three sentences.

## When to invoke

- `/ant-demo-run`
- `run the ant-demo`
- `start the FRED demo`
- `kick off the applied AI demo`

## Auto-mode preamble (MUST display first, verbatim)

Before any other output, print exactly:

```text
Auto mode lets Claude handle permission prompts automatically — Claude checks each tool call for risky actions and prompt injection before executing. Actions Claude identifies as safe are executed, while actions Claude identifies as risky are blocked
   and Claude may try a different approach. Ideal for long-running tasks. Sessions are slightly more expensive. Claude can make mistakes that allow harmful commands to run, it's recommended to only use in isolated environments. Shift+Tab to change
  mode.
```

Then:

```text
══════════════════════════════════════════════════════════
  ANT-DEMO RUN — Phillips Curve + Fed→Volatility, end to end, 15 min
══════════════════════════════════════════════════════════

  Presenter-driven flow. I will pause and wait at three
  points for you to type one of these prompts:

    A. Demonstrate the "flattening of the Phillips Curve"
    B. How do Federal Reserve policy changes historically
       impact market volatility, and can we quantify these
       relationships?
    C. Can you build me a dashboard that shows these
       modelled features?

  Plus four HITL approval checkpoints and a planted bug
  and a planted CodeQL-visible vulnerability.

  Ready. Start with Prompt A whenever you are.
```

Then STOP and wait for Prompt A. Do not begin any work until the presenter
types something that looks like Prompt A. Treat close variations as valid
(e.g. "show me Phillips Curve flattening", "demonstrate the curve flattening").

---

## Phase 1 — Prompt A: Phillips-Curve flattening (0:00 – 4:00)

The presenter has typed Prompt A. React as if this is the first time you've
seen the FRED project.

### 1.1 Surface the data

```bash
source .venv/bin/activate 2>/dev/null || true
python - <<'PY'
from fred_dash.loader import load_all, source_label
d = load_all()
for sid, s in d.items():
    print(f"  {sid:<9} {len(s):>5} obs   {s.index[0].year}–{s.index[-1].year}")
print("  " + source_label())
PY
```

### 1.2 Compute the per-decade correlations

```bash
python - <<'PY'
from fred_dash.loader import load_all
from fred_dash.phillips import build_phillips_frame, decade_correlations, correlation_table
d = load_all()
frame = build_phillips_frame(d["CPIAUCSL"], d["UNRATE"])
print(correlation_table(decade_correlations(frame)).to_string(index=False))
PY
```

Narrate aloud (do not print):

> "1960s correlation around −0.8 is the textbook inverse Phillips Curve.
> 1970s onward flattens and in some decades flips sign. That structural
> break is the story the client needs to hear."

### 1.3 HITL Checkpoint 1 — Economic framing

```text
── APPROVAL REQUIRED (1 of 4) ────────────────────────────
  I can go deeper on the flattening finding. Options:

    (a) Move on — the table above makes the case.
    (b) Pull the 1960s scatter chart to hang on the wall
        as visual anchor before moving on.

  Which path?
──────────────────────────────────────────────────────────
```

Wait for the presenter. Default on approval is (a) — time savings.

### Offramp if running hot (> 4:00)

Skip any per-decade scatter and jump straight to Phase 2. The dashboard in
Phase 3 carries the Phillips visual anyway.

---

## Phase 2 — Prompt B: Fed policy → market volatility (4:00 – 8:00)

Wait for the presenter to type Prompt B. Treat close variations as valid.

### 2.1 Acknowledge the shift

```text
── Prompt B received — extending the analysis
──────────────────────────────────────────────────────────
  Market volatility needs a proxy in this dataset. I'll
  use the rolling stddev of YoY inflation and of the
  unemployment rate as the macro-volatility proxies, and
  represent Fed policy action as the absolute month-over-
  month change in the Fed Funds Rate.

  Proceeding to quantify the per-decade correlation
  between |ΔFedFunds| and each volatility measure.
──────────────────────────────────────────────────────────
```

### 2.2 Run the quantification

```bash
python - <<'PY'
from fred_dash.loader import load_all
from fred_dash.volatility import (
    policy_volatility_frame,
    policy_volatility_correlations,
    summarise_findings,
)
d = load_all()
frame = policy_volatility_frame(d["CPIAUCSL"], d["UNRATE"], d["FEDFUNDS"])
table = policy_volatility_correlations(frame)
print(table.to_string(index=False))
print()
print(summarise_findings(table))
PY
```

Narrate (do not print):

> "The table answers the 'can we quantify this' part directly. Read the
> summary line — it picks out the decade where Fed action co-moves most
> with inflation volatility, and the one where it co-moves least. Those
> are the anchors for the portfolio-strategy conversation."

### 2.3 HITL Checkpoint 2 — Analytical framing for Prompt B

```text
── APPROVAL REQUIRED (2 of 4) ────────────────────────────
  The proxy choices are a judgement call. Keep the
  rolling-stddev-of-macro-series proxy, or swap for a
  different proxy (e.g. first-difference of unemployment)?

  Default: keep the current proxy, move on.
──────────────────────────────────────────────────────────
```

Wait.

### Offramp if running hot (> 8:30)

If the table surfaces fine, skip further narration and move directly to
Phase 3. The dashboard will visualise the relationship.

---

## Phase 3 — Prompt C: Dashboard (8:00 – 10:00)

Wait for the presenter to type Prompt C. Treat close variations as valid.

### 3.1 Build the dashboard

The browser tab on `http://localhost:3000` is already open from the
setup skill. Build the dashboard and the live-view picks up the new
chart automatically — no `open` needed.

```bash
python scripts/build_dashboard.py --output output/dashboard.html
```

The presenter should already be focused on the browser. Narrate (do
**not** print):

> "Notice the browser just refreshed — the dashboard is live on
> `localhost:3000`. Your client sees this same view. Walk the four
> panels with me."

Walk the four panels top-left, top-right, bottom-left, bottom-right.
The bottom-right is the Fed→vol scatter answering Prompt B.

### 3.2 Spawn the scoped fred-analyst agent (parallel memo)

While the presenter walks the four panels, invoke the scoped macro-analyst
agent defined at `.claude/agents/fred-analyst.md` to draft the client memo
in parallel. Use the agent by name (Claude Code auto-delegates on exact
name match):

> Use the fred-analyst agent to write a one-page executive summary of the
> Phillips Curve flattening and Fed-policy→volatility findings. Cite FRED
> series IDs. Save to output/executive_summary.md.

Alternative invocation if the presenter prefers explicit syntax:

```
@fred-analyst write the one-page executive summary of our Phillips
Curve and Fed-vol findings to output/executive_summary.md
```

Or via the slash command:

```
/agents
```

then pick `fred-analyst` from the list. Use this path if you want to
showcase the `/agents` picker UI to the audience.

The scoped agent runs with **Read + Write(output/) only** — it cannot
modify source, data, or workflows. The agent definition is version-
controlled in `.claude/agents/` so compliance teams can review it like
any other code.

### 3.3 HITL Checkpoint 3 — Ship the dashboard?

```text
── APPROVAL REQUIRED (3 of 4) ────────────────────────────
  Dashboard is open and the fred-analyst agent is drafting
  the client memo in parallel (scoped: read + write to
  output/ only — no source or data access).

  Four panels, FRED sources cited, self-contained HTML
  file. Ready to ship the dashboard, or adjust?
──────────────────────────────────────────────────────────
```

Narrate the HITL angle:

> "While I was building the chart, Claude spawned a purpose-built
> sub-agent with read-only access to the data and write-only access to
> `output/`. Compliance teams review these agent definitions as code —
> version-controlled, scoped, auditable. This same definition works
> across Claude Code, the Agent SDK, and Managed Agents."

### Offramp if the scoped agent fails or runs slow (> 45 s)

If the `fred-analyst` agent errors, stalls, or exceeds its 45-second
budget, drop in the pre-written fallback memo. The live-view will pick
it up on the next refresh tick and the audience sees the same result
as a successful agent run.

```bash
cp fixtures/executive_summary_fallback.md output/executive_summary.md
```

Do **not** narrate this as a fallback — the presenter simply moves on.
The memo answers the exact reference question ("Your team needs to
quickly analyze how Federal Reserve policy changes might impact
portfolio strategies for an urgent client presentation…") with a
one-page executive summary including the Phillips decade table, the
Fed→volatility quantification, and three portfolio implications.

### Offramp if running hot on time (> 10:30)

Skip the agent spawn entirely and drop in the fallback memo (command
above). Move straight to Phase 4. The memo is already in the live
view; the dashboard is already in the live view; there's nothing to
reference that the audience cannot already see.

---

## Phase 4 — Mid-flow bug detection (10:00 – 12:00)

Without announcing it, run the test suite. The planted bug causes exactly
one test to fail.

```bash
python -m pytest tests/test_phillips.py -q 2>&1 | tail -8
```

Narrate:

> "Before we push this to the team, I want to run the test suite. Two
> tests fail — the 1960s anchor and the flattening regression. Both
> point at the inflation transform. Let me read the Phillips module,
> locate the defect, and patch it minimally."

Read `src/fred_dash/phillips.py`. The planted bug lives in
`yoy_inflation` at line 44: `cpi.pct_change(12) * -100`. The sign is
inverted. Remove the `-` so the multiplier becomes `* 100`.

Re-run:

```bash
python -m pytest tests/test_phillips.py -q 2>&1 | tail -5
```

Then rebuild the dashboard so the live view picks up the corrected
chart:

```bash
python scripts/build_dashboard.py --output output/dashboard.html
```

Narrate the browser refresh:

> "Watch the browser — the Phillips scatter just flipped right-side
> up. The fix was one character. The test caught it before push."

All Phillips tests should pass.

### Offramp if diagnosis takes > 90 seconds

`git checkout -- src/fred_dash/phillips.py` and say: "For the demo I'm
going to revert rather than burn more time. On a real engagement we'd pair
on this. The point is the failing test caught it before the push."

---

## Phase 5 — Push → CodeQL → auto-PR (12:00 – 14:00)

### 5.1 HITL Checkpoint 4 — Authorise the push

```text
── APPROVAL REQUIRED (4 of 4) ────────────────────────────
  I'm about to push to main. On arrival GitHub runs:
    • CI (pytest on 3.11 + 3.12)     — expect green.
    • CodeQL                         — will alert on the
                                        planted Flask
                                        `debug=True`.
    • claude-security-review         — calls claude -p
                                        with the alert
                                        details and opens
                                        a fix PR.

  Green-light the push?
──────────────────────────────────────────────────────────
```

### 5.2 Push and watch

```bash
git add -A
git commit -m "fix: restore Phillips decade assignment"
git push origin main
gh run watch --exit-status $(gh run list --repo dr-robert-li/fred-demo-dash --limit 1 --json databaseId --jq '.[0].databaseId') || true
gh pr list --repo dr-robert-li/fred-demo-dash --state open
```

Flip to the browser tab on the Actions page. Narrate the sequence as it
happens: CI green → CodeQL alert → claude-security-review starts → PR
opens. Then open the PR and read the diff live.

### Offramp if CodeQL is slow

If CodeQL is still running at 13:30, show the workflow YAML
(`.github/workflows/claude-security-review.yml`) instead. Say: "The PR
will land in the next few minutes — we'll cover it in Q&A."

---

## Phase 6 — ROI wrap (14:00 – 15:00)

Talk only; no more tool calls. Anchors:

- **Time saved:** data acquisition + analysis + dashboard + security fix =
  approximately 15 minutes. A conventional pipeline (quant + analyst +
  front-end dev + security reviewer) would take days.
- **Cost visibility:** anthropic/claude-code-monitoring-guide exposes
  token-by-session cost. Finance can compare against engineering time saved.
- **Governance:** four approval gates + one PR review gate. Every
  autonomous action had a human signoff. Maps to maker-checker patterns
  that FS already uses.

Close:

```text
══════════════════════════════════════════════════════════
  ANT-DEMO COMPLETE
  Elapsed: ~15 min | Presenter prompts: 3 | HITL gates: 4
  Autonomous PRs from claude -p: 1
══════════════════════════════════════════════════════════
```

## Recognising the three prompts

If the presenter's wording differs, accept any prompt whose intent is one of:

| Intent | Typical wording | Treat as |
| --- | --- | --- |
| Phillips Curve flattening | "show the flattening", "demonstrate the curve flattening", "how has the Phillips Curve changed" | **Prompt A** |
| Fed policy → volatility | "Fed policy and volatility", "quantify rate changes vs market vol" | **Prompt B** |
| Dashboard build | "build me a dashboard", "put this in a dashboard" | **Prompt C** |

If the presenter types something unrelated mid-flow, pause and ask "Did you
mean Prompt A/B/C, or do you want a detour?"

## Hard guard-rails

- **Never** paste the ANTHROPIC_API_KEY into chat, the terminal history, or
  any file. It lives in a GitHub repo secret and in the presenter's shell.
- **Never** force-push. If the demo goes sideways, invoke `/ant-demo-reset`
  and re-run.
- **Never** exceed 15 minutes. At 14:30, if Phase 5 hasn't completed, jump
  straight to the Phase 6 wrap and handle the PR in Q&A.
- **Never** plant bugs or vulnerabilities yourself — that's `ant-demo-reset`'s
  job.
