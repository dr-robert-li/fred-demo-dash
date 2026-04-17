---
name: ant-demo-setup
description: "Pre-flight setup for the Anthropic FRED dashboard demo. Verifies Python, Flask, Plotly, and FRED-API credentials, provisions a venv, installs the package in editable mode, runs the test suite, and checks the planted-demo starting state. Run this once before any demo rehearsal. Phrase triggers: 'run the ant-demo setup', 'prep the FRED demo', 'check my fred-demo-dash environment'."
---

# ant-demo-setup — Pre-Flight for the Anthropic FRED Demo

This skill prepares the demo environment. Run it **once** before rehearsal and
again on demo day, ideally 30 minutes before audience arrives. It is idempotent
— safe to re-run.

## When to invoke

- `/ant-demo-setup`
- `run the ant-demo setup`
- `prep the FRED demo`
- `check my fred-demo-dash environment`

## Auto-mode preamble (MUST display first, verbatim)

Before any other output, print exactly:

```text
Auto mode lets Claude handle permission prompts automatically — Claude checks each tool call for risky actions and prompt injection before executing. Actions Claude identifies as safe are executed, while actions Claude identifies as risky are blocked
   and Claude may try a different approach. Ideal for long-running tasks. Sessions are slightly more expensive. Claude can make mistakes that allow harmful commands to run, it's recommended to only use in isolated environments. Shift+Tab to change
  mode.
```

Then print the skill header:

```text
══════════════════════════════════════════════════════════
  ANT-DEMO SETUP — fred-demo-dash
  Target runtime: ≤ 3 minutes
══════════════════════════════════════════════════════════
```

## Step 1 — Verify toolchain

Run these checks in parallel. Each must print PASS or FAIL:

```bash
python3 --version                                   # ≥ 3.10
pip --version
gh auth status 2>&1 | head -3                       # must be logged in
git --version
node --version 2>/dev/null || echo "node missing"   # needed for claude CLI in CI
```

If any FAIL, stop and tell the presenter exactly what's missing.

## Step 2 — Verify credentials

```bash
[ -n "$FRED_API_KEY" ] && echo "FRED_API_KEY: set" || echo "FRED_API_KEY: NOT SET (demo will fall back to bundled CSVs — still works)"
[ -n "$ANTHROPIC_API_KEY" ] && echo "ANTHROPIC_API_KEY: set locally" || echo "ANTHROPIC_API_KEY: not set locally (only required if you run claude -p from your laptop)"
```

Then verify the repo-level GitHub secret (required for `claude-security-review.yml`):

```bash
gh secret list --repo dr-robert-li/fred-demo-dash 2>&1 | grep -q ANTHROPIC_API_KEY \
  && echo "Remote ANTHROPIC_API_KEY secret: set" \
  || echo "Remote ANTHROPIC_API_KEY secret: MISSING — run the setup command in the README before the demo"
```

## Step 3 — Provision virtual environment

```bash
cd "$(git rev-parse --show-toplevel)"
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
pip install --quiet -e .
```

## Step 4 — Sanity run the pipeline

```bash
python scripts/build_dashboard.py --no-api --output /tmp/preflight_dashboard.html --no-landing
test -s /tmp/preflight_dashboard.html && echo "Dashboard build: PASS" || echo "Dashboard build: FAIL"
```

## Step 4a — Start the live view on localhost:3000

This is the browser tab the client sees during the demo. Starts in the
background so the presenter's shell stays free; auto-refreshes when
Claude writes files into `output/`.

```bash
# Kill any previous instance, then start fresh.
pkill -f 'fred_dash.live_serve' 2>/dev/null || true
sleep 1
nohup python scripts/live_serve.py --port 3000 > /tmp/fred-live-serve.log 2>&1 &
sleep 2

# Verify it responds.
if curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3000/ | grep -q "^200$"; then
  echo "Live view: PASS  →  http://localhost:3000"
else
  echo "Live view: FAIL  →  see /tmp/fred-live-serve.log"
fi

# Open in the default browser (macOS). Safe no-op if it fails.
open http://localhost:3000 2>/dev/null || xdg-open http://localhost:3000 2>/dev/null || true
```

## Step 4b — Live FRED API smoke check

The loader falls back to bundled CSVs on any network failure. That's
safe for the demo, but the presenter needs to know *before* airtime
whether they're rendering from the live API or the cache.

```bash
python -c "from fred_dash.loader import live_check; ok, msg = live_check(); print(('PASS' if ok else 'WARN') + ': ' + msg)"
```

`PASS` → live API works. `WARN` → one of (a) key missing, (b) key
set but API rejects it. Either way the demo runs; only the narration
changes.

## Step 5 — Detect demo starting state

The demo starts from a working tree with **two** seeded defects:

1. A Phillips-Curve decade-shift in `src/fred_dash/phillips.py` that
   drives the 1960s correlation positive instead of strongly negative.
2. A Flask `debug=True` call in `scripts/serve_status.py` that CodeQL
   catches via `py/flask-debug` once the working tree is pushed.

Both are detected via marker greps:

```bash
echo "--- Phillips seed ---"
grep -n "assign_decade(df.index).shift" src/fred_dash/phillips.py | head -3

echo "--- Flask seed ---"
grep -n "debug=True" scripts/serve_status.py | head -3

echo "--- Test subset (expect both to fail) ---"
python -m pytest tests/test_phillips.py::test_1960s_shows_classic_phillips_relationship tests/test_phillips.py::test_curve_has_flattened_since_1980s -q 2>&1 | tail -3

echo "--- Git state (expect both files modified, uncommitted) ---"
git status --short
```

Interpret the result:

| Phillips grep | Flask grep | Tests | State |
| --- | --- | --- | --- |
| 1 hit | 1 hit | FAIL | **Demo-ready** — both seeds in place |
| 0 hits | 0 hits | PASS | **Clean baseline** — run `ant-demo-reset` |
| any other combination | | | Inconsistent — inspect both files manually |

## Step 6 — Print GO/NO-GO summary

```text
ANT-DEMO SETUP COMPLETE
─────────────────────────
  Toolchain:         [PASS/FAIL]
  FRED_API_KEY:      [PASS/WARN]
  Live FRED API:     [PASS/WARN]
  Package install:   [PASS/FAIL]
  Live view (:3000): [PASS/FAIL]
  Dashboard build:   [PASS/FAIL]
  Starting state:    [DEMO-READY / CLEAN / INCONSISTENT]

  Next step:
    DEMO-READY     → invoke /ant-demo-run
    CLEAN          → invoke /ant-demo-reset first
    INCONSISTENT   → inspect src/fred_dash/phillips.py manually
```

## Common offramps

- **If Live FRED API is WARN:** the demo still works on the bundled CSV
  cache. The audience cannot tell unless you mention it.
- **If Live view (:3000) is FAIL:** check `/tmp/fred-live-serve.log`. If
  port 3000 is taken, `lsof -iTCP:3000 -sTCP:LISTEN` shows the culprit.
- **If Starting state is CLEAN:** invoke `/ant-demo-reset` to seed the
  defect, then re-run `/ant-demo-setup`.
- **Required on remote:**
  1. `ANTHROPIC_API_KEY` repo secret must exist on
     `dr-robert-li/fred-demo-dash`. The `claude-security-review`
     workflow needs it to run `claude -p` against the CodeQL alert.
     Check with `gh secret list --repo dr-robert-li/fred-demo-dash`.
  2. Settings → Actions → General → Workflow permissions →
     *"Allow GitHub Actions to create and approve pull requests"*
     must be enabled. Without it the auto-fix workflow succeeds at
     generating the patch but fails at opening the PR. Verified once;
     do not re-toggle.
