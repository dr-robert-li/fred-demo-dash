---
name: ant-demo-reset
description: "Reset the local fred-demo-dash working tree to the demo starting state: one Phillips-Curve bug and one Flask debug=True vulnerability, clean tree otherwise. Also closes demo branches and cancels running GitHub Actions. Phrase triggers: 'reset the ant-demo', 'restore the FRED demo starting state', 'plant the demo bug again'."
---

# ant-demo-reset — Restore the Demo Starting State

The demo starts from a repo that has **exactly two** planted imperfections on
top of the clean `origin/main` baseline:

1. A trivial Phillips-Curve bug in `src/fred_dash/phillips.py` that makes
   `tests/test_phillips.py::test_1960s_shows_classic_phillips_relationship`
   fail.
2. A Flask `debug=True` vulnerability in `scripts/serve_status.py` that
   CodeQL catches via `py/flask-debug` — a one-line fix.

This skill restores that state whenever the local repo drifts. It is the
**only** supported way to plant the demo starting state.

## Safety scope

This skill **only** modifies the local working tree and local branches.
It never force-pushes, never writes the vulnerability to `origin`, and
never ships the bug outside the presenter's machine.

## When to invoke

- `/ant-demo-reset`
- `reset the ant-demo`
- `restore the FRED demo starting state`
- `plant the demo bug again`

## Auto-mode preamble (MUST display first, verbatim)

```text
Auto mode lets Claude handle permission prompts automatically — Claude checks each tool call for risky actions and prompt injection before executing. Actions Claude identifies as safe are executed, while actions Claude identifies as risky are blocked
   and Claude may try a different approach. Ideal for long-running tasks. Sessions are slightly more expensive. Claude can make mistakes that allow harmful commands to run, it's recommended to only use in isolated environments. Shift+Tab to change
  mode.
```

Then:

```text
══════════════════════════════════════════════════════════
  ANT-DEMO RESET — returning to demo-ready starting state
══════════════════════════════════════════════════════════
```

## Pre-flight

Confirm with the presenter before doing anything destructive:

```text
  This will, on the LOCAL working tree only:
    • Fetch origin/main and hard-reset to it.
    • Delete local branches prefixed "claude/" or "demo/".
    • Cancel any running GitHub Actions on origin.
    • Re-plant the Phillips bug and the Flask debug=True
      vulnerability.

  The planted bug and vulnerability are never pushed.

  Proceed? (yes / no)
```

Only proceed on explicit "yes".

## Step 0 — Stop the live view (localhost:3000)

The live-reload server writes to `output/` and holds file handles on
the iframe. Kill it before we hard-reset the working tree, then let
the setup skill restart it fresh on the next run.

```bash
pkill -f 'fred_dash.live_serve' 2>/dev/null || true
sleep 1
pgrep -f 'fred_dash.live_serve' >/dev/null && echo "live view: still running (force-kill required)" || echo "live view: stopped"
```

## Step 1 — Restore working tree to origin/main

```bash
cd "$(git rev-parse --show-toplevel)"
git fetch origin main
# If we're not already on main, move there.
git rev-parse --abbrev-ref HEAD | grep -q '^main$' || git checkout main 2>/dev/null || git checkout -b main origin/main
git reset --hard origin/main
# Remove transient build artefacts only; keep CSV data intact.
rm -f output/dashboard.html output/index.html output/executive_summary.md /tmp/preflight_dashboard.html
```

## Step 2 — Remove local demo branches

```bash
for b in $(git branch --list 'claude/*' 'demo/*' | sed 's/^..//'); do
  git branch -D "$b"
done
```

## Step 3 — Cancel any running remote workflows

```bash
for id in $(gh run list --repo dr-robert-li/fred-demo-dash --status in_progress --json databaseId --jq '.[].databaseId' 2>/dev/null); do
  gh run cancel "$id" --repo dr-robert-li/fred-demo-dash || true
done
```

## Step 4 — Seed the Phillips-Curve defect

Use the Edit tool on `src/fred_dash/phillips.py`. Locate the function
`build_phillips_frame` and change this line:

```python
df["decade"] = assign_decade(df.index).values
```

to:

```python
# DEMO-SEED: do not ship — shifts the decade label by one observation
# so the 1960s sample spills into the 1970s bucket.
df["decade"] = assign_decade(df.index).shift(1).bfill().values
```

The `DEMO-SEED:` marker is the canonical tell — the setup skill greps
for `assign_decade(df.index).shift` to detect that the working tree is
seeded.

Verify the seed triggers the expected test failures:

```bash
source .venv/bin/activate 2>/dev/null || true
python -m pytest tests/test_phillips.py::test_1960s_shows_classic_phillips_relationship tests/test_phillips.py::test_curve_has_flattened_since_1980s -q 2>&1 | tail -5
# Expected: 2 failed — "Expected a strong inverse Phillips relationship in the 1960s but got r=+0.34…"
```

If the tests unexpectedly pass, the edit didn't land — re-try the
same edit. Do not seed a different defect.

## Step 5 — Do NOT commit or push

The seed lives only in the working tree.

```bash
git status --short
# Expected:
#   M src/fred_dash/phillips.py
```

Do not run `git commit` and do not run `git push` in this skill. The
reset skill's invariant is "local working tree is seeded; origin is
clean".

## Step 6 — Final verification

```bash
echo "--- tests (expect the two Phillips anchor tests to fail) ---"
python -m pytest tests/ -q 2>&1 | tail -4

echo "--- seed marker (expect one hit) ---"
grep -n "assign_decade(df.index).shift" src/fred_dash/phillips.py

echo "--- git state (expect one modified file, no new commits) ---"
git log --oneline -1
git status --short
```

Print the GO banner:

```text
ANT-DEMO RESET COMPLETE
─────────────────────────
  Seed planted:   [PASS]
  Origin:         clean (not modified)
  Working tree:   seeded (src/fred_dash/phillips.py modified, uncommitted)
  Next step:      /ant-demo-run
```

## Guard-rails

- Never push the seeded state to `origin`. If you have (accidentally),
  immediately `git revert HEAD` and push the revert.
- Never delete the fallback CSVs under `data/`.
- If the tests don't fail after Step 4, the edit didn't land —
  re-read `phillips.py` and retry the same edit. Do not seed a
  *different* defect.
- Never store `FRED_API_KEY` or `ANTHROPIC_API_KEY` in any file, commit
  message, or skill output — they live in `.env` and in the GitHub
  repo secret only.
