# fred-demo-dash

An interactive analytics dashboard for Federal Reserve Economic Data (FRED) with
a focus on the **Phillips Curve** — the historical relationship between
inflation and unemployment — and how that relationship has shifted decade by
decade since 1960.

The project ships three surfaces:

1. **`fred_dash` Python package** — data loading (live FRED API with CSV
   fallback), YoY-inflation transforms, decade correlation analysis, and a
   Plotly dashboard renderer.
2. **Plotly HTML dashboard** — a single-file `dashboard.html` with three
   interactive panels, professional dark theme, and NBER recession shading.
3. **Flask status service** — a lightweight `/health` and `/series/<id>`
   preview app for ops smoke-testing.

## Quick start

```bash
git clone https://github.com/dr-robert-li/fred-demo-dash.git
cd fred-demo-dash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

# Build the dashboard (uses bundled CSVs if FRED_API_KEY is not set)
python scripts/build_dashboard.py
open output/dashboard.html
```

Set `FRED_API_KEY` in your environment to pull live data from the
[FRED API](https://fred.stlouisfed.org/docs/api/api_key.html). Without it, the
bundled CSV cache under `data/` is used — the API call and cache formats are
interchangeable.

## Live dashboard server

The project ships a lightweight live-reload server that renders a branded
landing page (FinTechCo wordmark, Poppins/Lora, three FRED snapshot cards)
and auto-refreshes the browser whenever anything under `output/` changes.

```bash
python scripts/live_serve.py --port 3000
# open http://localhost:3000
```

- The landing pulls the latest FEDFUNDS, CPIAUCSL, and UNRATE values on
  startup and displays them as hero cards.
- When `output/dashboard.html` is written (e.g. by `build_dashboard.py`),
  the browser refreshes and embeds it in an iframe.
- When `output/executive_summary.md` appears, a memo section renders
  underneath the dashboard.
- Bind to `127.0.0.1` only by design — not exposed over the network.

The visual tokens (colours, fonts, decade-colour ramp) live in
`src/fred_dash/branding.py` and are shared with the Plotly dashboard so
the two surfaces stay in sync.

## Running the status service

```bash
python scripts/serve_status.py --host 127.0.0.1 --port 5000
```

Endpoints:

| Path | Description |
| --- | --- |
| `/` | Static status landing page |
| `/health` | JSON liveness probe |
| `/series/<FEDFUNDS\|CPIAUCSL\|UNRATE>?limit=N` | Last N observations for an allow-listed series |

`--debug` is available for local development only. **Never** run the status app
with `--debug` in production — debug mode exposes the Werkzeug console, which is
a remote-code-execution vector. The CodeQL `py/flask-debug` rule enforces this.

## Tests

```bash
pytest tests/ -v
```

The suite covers the loader, Phillips Curve transforms, the dashboard renderer,
and the Flask app. The single most important empirical anchor is
`test_1960s_shows_classic_phillips_relationship` — the 1960s correlation
between year-over-year inflation and monthly unemployment should be strongly
negative (r < −0.4). If that regresses, something upstream is wrong with date
parsing, differencing, or decade assignment.

## Project layout

```
fred-demo-dash/
├── .github/workflows/
│   ├── ci.yml                      # pytest on push + PR
│   ├── codeql.yml                  # CodeQL default analysis
│   └── claude-security-review.yml  # Auto-fix PRs for CodeQL alerts via `claude -p`
├── .claude/
│   ├── skills/                     # ant-demo-* runnable skills
│   └── agents/                     # scoped agent definitions
├── data/                           # CSV fallback cache for FEDFUNDS, CPIAUCSL, UNRATE
├── src/fred_dash/                  # Python package
├── scripts/                        # CLI entry-points
├── tests/                          # pytest suite
├── output/                         # generated HTML (gitignored)
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Phillips Curve — the short version

The Phillips Curve (Phillips, 1958) describes the historical inverse relationship
between inflation and unemployment: when unemployment falls, wages and prices
rise faster, and vice-versa. It was a cornerstone of 1960s monetary policy.

Empirically, the relationship broke in the 1970s (stagflation) and has
*flattened* progressively since. This project quantifies that shift by computing
Pearson correlations per decade over the same three series the Federal Reserve
uses in its own analysis — `FEDFUNDS`, `CPIAUCSL`, `UNRATE`.

Sources:

- [FEDFUNDS — Federal Funds Effective Rate](https://fred.stlouisfed.org/series/FEDFUNDS)
- [CPIAUCSL — Consumer Price Index, All Urban Consumers](https://fred.stlouisfed.org/series/CPIAUCSL)
- [UNRATE — Unemployment Rate](https://fred.stlouisfed.org/series/UNRATE)
- [NBER Business Cycle Dating Committee](https://www.nber.org/research/business-cycle-dating)

## Automated security remediation

`claude-security-review.yml` runs after every CodeQL analysis on `main`. If
CodeQL raises an alert, the workflow installs the Claude Code CLI and invokes
`claude -p` with the alert details. Claude reads the file, applies the minimal
remediation, re-runs the test suite, and opens a pull request for a human to
review and merge.

This pattern keeps automated remediation *auditable* — the PR diff, the
passing tests, and the human review gate are all preserved. The workflow
requires a repository secret named `ANTHROPIC_API_KEY`.

## License

MIT — see [LICENSE](LICENSE).
