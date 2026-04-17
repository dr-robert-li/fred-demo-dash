"""Lightweight Flask status/health service.

Purpose: give operators a one-page status view (``/``) plus a JSON health
probe (``/health``) and a small preview endpoint (``/series/<id>``) for
smoke-testing the data layer before the full dashboard run.

This is intentionally separate from the dashboard HTML so deployments that
only need a liveness signal don't have to ship Plotly.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone

from flask import Flask, jsonify, request

from fred_dash import __version__, branding
from fred_dash.loader import DEFAULT_SERIES, load_series

ALLOWED_SERIES: frozenset[str] = frozenset(DEFAULT_SERIES)


def _index_html() -> str:
    """Return the branded status landing HTML."""
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>FRED Dash Status · {branding.WORDMARK}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{branding.GOOGLE_FONTS_URL}" rel="stylesheet" />
  <style>
    body {{
      margin: 0;
      background: {branding.SURFACE_DEFAULT};
      color: {branding.TEXT_PRIMARY};
      font-family: {branding.FONT_BODY};
      font-size: 15px;
      line-height: 1.55;
    }}
    .shell {{ max-width: 640px; margin: 0 auto; padding: 48px 36px; }}
    .brand {{
      font-family: {branding.FONT_HEADING};
      font-weight: 600;
      font-size: 28px;
      margin: 0;
      border-bottom: 2px solid {branding.PRIMARY};
      padding-bottom: 12px;
    }}
    .tagline {{
      color: {branding.TEXT_MUTED};
      font-size: 13px;
      margin: 10px 0 32px;
    }}
    h2 {{
      font-family: {branding.FONT_HEADING};
      font-weight: 600;
      font-size: 15px;
      color: {branding.PRIMARY};
      text-transform: uppercase;
      letter-spacing: 0.1em;
      margin: 28px 0 10px;
    }}
    ul {{ padding-left: 20px; margin: 0; }}
    li {{ margin: 6px 0; }}
    a {{ color: {branding.SECONDARY}; text-decoration: none; }}
    a:hover {{ color: {branding.PRIMARY_DEEP}; }}
    code {{
      font-family: {branding.FONT_CODE};
      background: {branding.SURFACE_NEUTRAL};
      padding: 1px 6px;
      border-radius: 3px;
      font-size: 13px;
    }}
    .version {{
      font-family: {branding.FONT_LABEL};
      font-size: 10px;
      letter-spacing: 0.15em;
      text-transform: uppercase;
      color: {branding.TEXT_MUTED};
      margin-top: 36px;
    }}
  </style>
</head>
<body>
  <div class="shell">
    <h1 class="brand">{branding.WORDMARK} · Status</h1>
    <p class="tagline">FRED Dash operational endpoints</p>

    <h2>Health</h2>
    <ul>
      <li><a href="/health">/health</a> — JSON liveness probe</li>
    </ul>

    <h2>Data preview</h2>
    <ul>
      <li><a href="/series/FEDFUNDS">/series/FEDFUNDS</a></li>
      <li><a href="/series/CPIAUCSL">/series/CPIAUCSL</a></li>
      <li><a href="/series/UNRATE">/series/UNRATE</a></li>
    </ul>
    <p>Add <code>?limit=N</code> (1–120) to control the tail length.</p>

    <p class="version">Version {__version__}</p>
  </div>
</body>
</html>"""


def create_app() -> Flask:
    app = Flask(__name__)

    @app.route("/")
    def index() -> str:
        return _index_html()

    @app.route("/health")
    def health():
        return jsonify(
            status="ok",
            version=__version__,
            using_live_api=bool(os.environ.get("FRED_API_KEY")),
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

    @app.route("/series/<series_id>")
    def series_preview(series_id: str):
        """Return the last N observations for a known series.

        ``series_id`` is validated against a hard allow-list so the
        endpoint cannot be used to fetch arbitrary FRED series.
        """
        if series_id not in ALLOWED_SERIES:
            return (
                jsonify(error="unknown series", allowed=sorted(ALLOWED_SERIES)),
                400,
            )
        try:
            limit = int(request.args.get("limit", "12"))
        except ValueError:
            return jsonify(error="limit must be an integer"), 400
        limit = max(1, min(limit, 120))
        series = load_series(series_id)
        tail = series.tail(limit)
        return jsonify(
            series_id=series_id,
            count=int(len(tail)),
            observations=[
                {"date": ts.isoformat(), "value": float(val)}
                for ts, val in tail.items()
            ],
        )

    return app


def run(host: str = "127.0.0.1", port: int = 5000, debug: bool = False) -> None:
    """Entry point used by ``python -m fred_dash.status_app`` and the CLI."""
    app = create_app()
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":  # pragma: no cover - manual entrypoint
    run()
