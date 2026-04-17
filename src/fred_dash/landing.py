"""Render the branded landing page served at ``http://localhost:3000``.

The landing is a single self-contained HTML file written to
``output/index.html``. It is regenerated:

* Once at live-server startup, with fresh FRED values.
* Every time a watched file under ``output/`` changes, so the iframe
  and memo section stay in sync with whatever Claude has just produced.

The page is intentionally CSS-only (no JS beyond what ``livereload``
injects) so it renders the same in any modern browser without build
tooling.
"""

from __future__ import annotations

import html
import time
from datetime import datetime, timezone
from pathlib import Path
from textwrap import dedent

import pandas as pd

from fred_dash import branding
from fred_dash.loader import DEFAULT_SERIES, load_all, source_label


SERIES_LABELS: dict[str, dict[str, str]] = {
    "FEDFUNDS": {
        "title": "Federal Funds Rate",
        "subtitle": "Effective rate, monthly",
        "unit": "%",
        "fred_url": "https://fred.stlouisfed.org/series/FEDFUNDS",
    },
    "CPIAUCSL": {
        "title": "Consumer Price Index",
        "subtitle": "All Urban Consumers, level",
        "unit": "",
        "fred_url": "https://fred.stlouisfed.org/series/CPIAUCSL",
    },
    "UNRATE": {
        "title": "Unemployment Rate",
        "subtitle": "Civilian, 16 yrs+",
        "unit": "%",
        "fred_url": "https://fred.stlouisfed.org/series/UNRATE",
    },
}


def _latest(series: pd.Series) -> tuple[str, float]:
    """Return (formatted observation date, value) for the last entry."""
    ts = series.index[-1]
    if not isinstance(ts, pd.Timestamp):
        ts = pd.to_datetime(ts)
    return ts.strftime("%b %Y"), float(series.iloc[-1])


def _fmt_value(value: float, unit: str) -> str:
    if unit == "%":
        return f"{value:.2f}%"
    return f"{value:,.1f}"


def _render_snapshot_card(series_id: str, series: pd.Series) -> str:
    meta = SERIES_LABELS[series_id]
    obs_date, value = _latest(series)
    return dedent(
        f"""\
        <article class="card">
          <header class="card__header">
            <span class="card__series-id">{series_id}</span>
            <a class="card__link" href="{meta['fred_url']}" target="_blank" rel="noopener">FRED ↗</a>
          </header>
          <h2 class="card__title">{meta['title']}</h2>
          <p class="card__value">{_fmt_value(value, meta['unit'])}</p>
          <p class="card__meta">{meta['subtitle']} · {obs_date}</p>
        </article>
        """
    )


def _render_dashboard_section(dashboard_path: Path) -> str:
    if dashboard_path.exists():
        cache_buster = int(dashboard_path.stat().st_mtime)
        src = f"{dashboard_path.name}?ts={cache_buster}"
        return dedent(
            f"""\
            <section class="panel">
              <header class="panel__header">
                <h2 class="panel__title">Interactive dashboard</h2>
                <span class="panel__status panel__status--ready">Analysis ready</span>
              </header>
              <iframe class="panel__iframe" src="{src}" title="FRED analytics dashboard"></iframe>
            </section>
            """
        )
    return dedent(
        """\
        <section class="panel panel--placeholder">
          <header class="panel__header">
            <h2 class="panel__title">Interactive dashboard</h2>
            <span class="panel__status panel__status--waiting">Awaiting analysis…</span>
          </header>
          <div class="panel__placeholder">
            <p>The dashboard will appear here after the demo's first analysis build.</p>
          </div>
        </section>
        """
    )


def _render_memo_section(memo_path: Path) -> str:
    if not memo_path.exists():
        return ""
    raw = memo_path.read_text(encoding="utf-8")
    escaped = html.escape(raw)
    return dedent(
        f"""\
        <section class="panel">
          <header class="panel__header">
            <h2 class="panel__title">Client executive summary</h2>
            <span class="panel__status panel__status--ready">Memo drafted</span>
          </header>
          <pre class="panel__memo">{escaped}</pre>
        </section>
        """
    )


def _css() -> str:
    return dedent(
        f"""\
        :root {{
          --primary: {branding.PRIMARY};
          --primary-deep: {branding.PRIMARY_DEEP};
          --secondary: {branding.SECONDARY};
          --tertiary: {branding.TERTIARY};
          --text: {branding.TEXT_PRIMARY};
          --text-muted: {branding.TEXT_MUTED};
          --surface-default: {branding.SURFACE_DEFAULT};
          --surface-neutral: {branding.SURFACE_NEUTRAL};
          --surface-light: {branding.SURFACE_LIGHT};
          --font-heading: {branding.FONT_HEADING};
          --font-body: {branding.FONT_BODY};
          --font-label: {branding.FONT_LABEL};
        }}
        * {{ box-sizing: border-box; }}
        html, body {{
          margin: 0;
          padding: 0;
          background: var(--surface-default);
          color: var(--text);
          font-family: var(--font-body);
          font-size: 15px;
          line-height: 1.55;
        }}
        a {{ color: var(--secondary); }}
        a:hover {{ color: var(--primary-deep); }}
        .shell {{ max-width: 1180px; margin: 0 auto; padding: 28px 36px 64px; }}
        .masthead {{
          display: flex;
          align-items: flex-end;
          justify-content: space-between;
          gap: 24px;
          padding: 0 0 20px;
          border-bottom: 2px solid var(--primary);
          margin-bottom: 28px;
        }}
        .masthead__brand {{
          font-family: var(--font-heading);
          font-weight: 600;
          font-size: 30px;
          letter-spacing: -0.01em;
          color: var(--text);
          margin: 0;
        }}
        .masthead__tagline {{
          font-family: var(--font-body);
          font-size: 14px;
          color: var(--text-muted);
          margin: 4px 0 0;
        }}
        .masthead__meta {{
          font-family: var(--font-label);
          font-size: 11px;
          text-transform: uppercase;
          letter-spacing: 0.1em;
          color: var(--text-muted);
        }}
        .card-grid {{
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
          gap: 20px;
          margin-bottom: 32px;
        }}
        .card {{
          background: var(--surface-light);
          border: 1px solid var(--surface-neutral);
          border-radius: 8px;
          padding: 20px 22px;
          box-shadow: 0 1px 2px rgba(20, 20, 19, 0.04);
          display: flex;
          flex-direction: column;
          gap: 6px;
        }}
        .card__header {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 4px;
        }}
        .card__series-id {{
          font-family: var(--font-label);
          font-weight: 700;
          font-size: 10px;
          letter-spacing: 0.18em;
          color: var(--primary);
          text-transform: uppercase;
        }}
        .card__link {{
          font-family: var(--font-label);
          font-size: 10px;
          color: var(--text-muted);
          text-decoration: none;
          letter-spacing: 0.1em;
          text-transform: uppercase;
        }}
        .card__link:hover {{ color: var(--primary); }}
        .card__title {{
          font-family: var(--font-heading);
          font-weight: 600;
          font-size: 14px;
          color: var(--text);
          margin: 0;
        }}
        .card__value {{
          font-family: var(--font-heading);
          font-weight: 700;
          font-size: 36px;
          color: var(--text);
          margin: 6px 0 0;
          line-height: 1.1;
        }}
        .card__meta {{
          font-family: var(--font-body);
          font-size: 12px;
          color: var(--text-muted);
          margin: 2px 0 0;
        }}
        .panel {{
          background: var(--surface-light);
          border: 1px solid var(--surface-neutral);
          border-radius: 8px;
          padding: 18px 22px 20px;
          margin-bottom: 22px;
        }}
        .panel--placeholder {{
          background: repeating-linear-gradient(
            135deg,
            var(--surface-default) 0,
            var(--surface-default) 10px,
            var(--surface-neutral) 10px,
            var(--surface-neutral) 20px
          );
        }}
        .panel__header {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 14px;
        }}
        .panel__title {{
          font-family: var(--font-heading);
          font-weight: 600;
          font-size: 18px;
          color: var(--text);
          margin: 0;
        }}
        .panel__status {{
          font-family: var(--font-label);
          font-size: 10px;
          font-weight: 700;
          letter-spacing: 0.15em;
          text-transform: uppercase;
          padding: 4px 10px;
          border-radius: 999px;
        }}
        .panel__status--ready {{
          background: var(--tertiary);
          color: var(--surface-light);
        }}
        .panel__status--waiting {{
          background: var(--surface-neutral);
          color: var(--text-muted);
        }}
        .panel__iframe {{
          width: 100%;
          height: 920px;
          border: 0;
          background: var(--surface-light);
        }}
        .panel__placeholder {{
          padding: 32px 20px;
          text-align: center;
          color: var(--text-muted);
          font-style: italic;
        }}
        .panel__memo {{
          font-family: var(--font-body);
          font-size: 14px;
          color: var(--text);
          background: var(--surface-default);
          border: 1px solid var(--surface-neutral);
          border-radius: 6px;
          padding: 18px 22px;
          white-space: pre-wrap;
          word-wrap: break-word;
          max-height: 540px;
          overflow: auto;
        }}
        .footer {{
          margin-top: 44px;
          padding-top: 18px;
          border-top: 1px solid var(--surface-neutral);
          font-family: var(--font-label);
          font-size: 10px;
          text-transform: uppercase;
          letter-spacing: 0.12em;
          color: var(--text-muted);
          display: flex;
          justify-content: space-between;
        }}
        """
    )


def render_landing(
    output_dir: str | Path = "output",
    *,
    series: dict[str, pd.Series] | None = None,
    wordmark: str = branding.WORDMARK,
    tagline: str = branding.TAGLINE,
) -> Path:
    """Render the landing page and return its path.

    ``series`` may be passed in to avoid a fresh FRED fetch (useful in
    tests); otherwise ``loader.load_all()`` is called on the spot.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    index_path = output_dir / "index.html"

    if series is None:
        series = load_all()

    cards_html = "\n".join(
        _render_snapshot_card(sid, series[sid]) for sid in DEFAULT_SERIES
    )
    dashboard_html = _render_dashboard_section(output_dir / "dashboard.html")
    memo_html = _render_memo_section(output_dir / "executive_summary.md")
    rendered_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    src_label = html.escape(source_label())

    body = dedent(
        f"""\
        <!doctype html>
        <html lang="en">
        <head>
          <meta charset="utf-8" />
          <meta name="viewport" content="width=device-width, initial-scale=1" />
          <title>{html.escape(wordmark)} · Economic Analysis</title>
          <link rel="preconnect" href="https://fonts.googleapis.com" />
          <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
          <link href="{branding.GOOGLE_FONTS_URL}" rel="stylesheet" />
          <style>{_css()}</style>
        </head>
        <body>
          <div class="shell">
            <header class="masthead">
              <div>
                <h1 class="masthead__brand">{html.escape(wordmark)}</h1>
                <p class="masthead__tagline">{html.escape(tagline)}</p>
              </div>
              <div class="masthead__meta">
                Live view · :3000<br />
                Rendered {rendered_at}
              </div>
            </header>
            <section class="card-grid">
              {cards_html}
            </section>
            {dashboard_html}
            {memo_html}
            <footer class="footer">
              <span>{src_label}</span>
              <span>Cache-bust {int(time.time())}</span>
            </footer>
          </div>
        </body>
        </html>
        """
    )

    index_path.write_text(body, encoding="utf-8")
    return index_path


__all__ = ["render_landing", "SERIES_LABELS"]
