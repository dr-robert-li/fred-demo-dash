"""Render the branded landing page served at ``http://localhost:3000``.

The landing is a single self-contained HTML file written to
``output/index.html``. It is regenerated:

* Once at live-server startup (blank state — wordmark only).
* Every time ``output/dashboard.html`` changes, so the iframe refreshes
  with the newly-built chart.

Layout rules for the simplified demo:

* No FRED snapshot cards, no tagline, no "awaiting analysis" placeholder.
* Before ``dashboard.html`` exists → just the wordmark. Empty body.
* Once ``dashboard.html`` exists → wordmark + full-width iframe,
  nothing else.

The page is intentionally CSS-only (no JS beyond what ``livereload``
injects) so it renders the same in any modern browser without build
tooling.
"""

from __future__ import annotations

import html
from pathlib import Path
from textwrap import dedent

import pandas as pd

from fred_dash import branding


def _render_dashboard_section(dashboard_path: Path) -> str:
    """Return the iframe markup, or an empty string if nothing has been built yet."""
    if not dashboard_path.exists():
        return ""
    cache_buster = int(dashboard_path.stat().st_mtime)
    src = f"{dashboard_path.name}?ts={cache_buster}"
    return dedent(
        f"""\
        <section class="panel">
          <iframe class="panel__iframe" src="{src}" title="FRED analytics dashboard"></iframe>
        </section>
        """
    )


def _css() -> str:
    return dedent(
        f"""\
        :root {{
          --primary: {branding.PRIMARY};
          --primary-deep: {branding.PRIMARY_DEEP};
          --text: {branding.TEXT_PRIMARY};
          --text-muted: {branding.TEXT_MUTED};
          --surface-default: {branding.SURFACE_DEFAULT};
          --surface-neutral: {branding.SURFACE_NEUTRAL};
          --surface-light: {branding.SURFACE_LIGHT};
          --font-heading: {branding.FONT_HEADING};
          --font-body: {branding.FONT_BODY};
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
        .shell {{ max-width: 1180px; margin: 0 auto; padding: 32px 36px 64px; }}
        .masthead {{
          padding: 0 0 18px;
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
        .panel {{
          background: var(--surface-light);
          border: 1px solid var(--surface-neutral);
          border-radius: 8px;
          overflow: hidden;
        }}
        .panel__iframe {{
          display: block;
          width: 100%;
          height: 780px;
          border: 0;
          background: var(--surface-light);
        }}
        """
    )


def render_landing(
    output_dir: str | Path = "output",
    *,
    series: dict[str, pd.Series] | None = None,  # kept for signature compat
    wordmark: str = branding.WORDMARK,
    tagline: str | None = None,  # kept for signature compat; unused
) -> Path:
    """Render the landing page and return its path.

    ``series`` and ``tagline`` are retained in the signature for backward
    compatibility with callers that pass them; neither is used now.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    index_path = output_dir / "index.html"

    dashboard_html = _render_dashboard_section(output_dir / "dashboard.html")

    body = dedent(
        f"""\
        <!doctype html>
        <html lang="en">
        <head>
          <meta charset="utf-8" />
          <meta name="viewport" content="width=device-width, initial-scale=1" />
          <title>{html.escape(wordmark)}</title>
          <link rel="preconnect" href="https://fonts.googleapis.com" />
          <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
          <link href="{branding.GOOGLE_FONTS_URL}" rel="stylesheet" />
          <style>{_css()}</style>
        </head>
        <body>
          <div class="shell">
            <header class="masthead">
              <h1 class="masthead__brand">{html.escape(wordmark)}</h1>
            </header>
            {dashboard_html}
          </div>
        </body>
        </html>
        """
    )

    index_path.write_text(body, encoding="utf-8")
    return index_path


__all__ = ["render_landing"]
