# fred-demo-dash

An interactive analytics dashboard for Federal Reserve Economic Data (FRED) with
a focus on the **Phillips Curve** — the historical relationship between
inflation and unemployment — and how that relationship has shifted decade by
decade since 1960.

The project ships three surfaces:

1. **`fred_dash` Python package** — data loading (live FRED API with CSV
   fallback), YoY-inflation transforms, decade correlation analysis, and a
   Plotly chart renderer.
2. **Branded HTML dashboard** — a single-file `output/dashboard.html` with
   the Phillips Curve scatter by decade on a warm light palette (Poppins /
   Lora, FinTechCo v5 brand tokens).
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

# Build the single-panel Phillips chart
python scripts/build_dashboard.py --phillips-only --output output/dashboard.html
open output/dashboard.html
```

Set `FRED_API_KEY` in your environment (or in `.env` — auto-loaded on import)
to pull live data from the
[FRED API](https://fred.stlouisfed.org/docs/api/api_key.html). Without a key,
the bundled CSV cache under `data/` is used — the API call and cache formats
are interchangeable.

The CLI also supports the legacy four-panel dashboard for API users and
rehearsals — omit `--phillips-only` to render the full layout:

```bash
python scripts/build_dashboard.py --output output/dashboard.html
```

## Live dashboard server

A lightweight live-reload server renders a branded landing page at
`http://localhost:3000`. The landing shows the **FinTechCo** wordmark until
`output/dashboard.html` appears; as soon as it does, the chart embeds in
full-width iframe and the browser auto-refreshes whenever the file is
rewritten.

```bash
python scripts/live_serve.py --port 3000
# open http://localhost:3000
```

- Starts blank — no FRED snapshot cards, no placeholder text.
- Embeds `output/dashboard.html` as soon as it exists.
- Binds `127.0.0.1` only by design — not exposed over the network.

The visual tokens (colours, fonts, decade-colour ramp) live in
`src/fred_dash/branding.py` and are shared with the Plotly chart so the two
surfaces stay in sync.

## Running the status service

```bash
python scripts/serve_status.py --host 127.0.0.1 --port 5000
```

Endpoints:

| Path | Description |
| --- | --- |
| `/` | Branded status landing page |
| `/health` | JSON liveness probe |
| `/series/<FEDFUNDS\|CPIAUCSL\|UNRATE>?limit=N` | Last N observations for an allow-listed series |

`--debug` is available for local development only. **Never** run the status
app with `--debug` in production — debug mode exposes the Werkzeug console,
which is a remote-code-execution vector. The CodeQL `py/flask-debug` rule
enforces this.

## Tests

```bash
pytest tests/ -v
```

The suite covers the loader (including the `live_check` preflight helper),
Phillips Curve transforms, the Plotly renderer, the Flask app, the branding
tokens, and the landing page. The single most important empirical anchor is
`test_1960s_shows_classic_phillips_relationship` — the 1960s correlation
between year-over-year inflation and monthly unemployment should be strongly
negative (r < −0.4). If that regresses, something upstream is wrong with
date parsing, differencing, or decade assignment.

## Project layout

```
fred-demo-dash/
├── .github/workflows/
│   ├── ci.yml                      # pytest on push + PR
│   ├── codeql.yml                  # CodeQL default analysis
│   └── claude-security-review.yml  # (dormant) auto-fix PRs via claude -p
├── .claude/
│   ├── skills/                     # ant-demo-* runnable skills
│   └── agents/                     # scoped agent definitions
├── data/                           # CSV fallback cache for FEDFUNDS, CPIAUCSL, UNRATE
├── src/fred_dash/                  # Python package
│   ├── branding.py                 # single source of truth for colour + type
│   ├── dashboard.py                # Plotly chart builders
│   ├── landing.py                  # render_landing() writes output/index.html
│   ├── live_serve.py               # livereload server on :3000
│   ├── loader.py                   # FRED API + CSV fallback
│   └── phillips.py                 # transforms and decade correlations
├── scripts/                        # CLI entry-points
├── fixtures/                       # non-ship reference memos
├── tests/                          # pytest suite
├── output/                         # generated HTML (gitignored)
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Phillips Curve — the short version

The Phillips Curve (Phillips, 1958) describes the historical inverse
relationship between inflation and unemployment: when unemployment falls,
wages and prices rise faster, and vice-versa. It was a cornerstone of 1960s
monetary policy.

Empirically, the relationship broke in the 1970s (stagflation) and has
*flattened* progressively since. This project quantifies that shift by
computing Pearson correlations per decade over the two series that define
the relationship — `CPIAUCSL` and `UNRATE` — with `FEDFUNDS` available for
supporting analysis.

Sources:

- [FEDFUNDS — Federal Funds Effective Rate](https://fred.stlouisfed.org/series/FEDFUNDS)
- [CPIAUCSL — Consumer Price Index, All Urban Consumers](https://fred.stlouisfed.org/series/CPIAUCSL)
- [UNRATE — Unemployment Rate](https://fred.stlouisfed.org/series/UNRATE)
- [NBER Business Cycle Dating Committee](https://www.nber.org/research/business-cycle-dating)

## Brand credit

Visual design mirrors the FinTechCo Claude Code v5 deck — Poppins (headings),
Lora (body), terracotta / blue / sage on an off-white ground.

## License

MIT — see [LICENSE](LICENSE).
