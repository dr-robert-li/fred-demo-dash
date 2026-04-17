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

from fred_dash import __version__
from fred_dash.loader import DEFAULT_SERIES, load_series

ALLOWED_SERIES: frozenset[str] = frozenset(DEFAULT_SERIES)


def create_app() -> Flask:
    app = Flask(__name__)

    @app.route("/")
    def index() -> str:
        return (
            "<h1>FRED Dash Status</h1>"
            f"<p>Version: {__version__}</p>"
            "<ul>"
            "<li><a href='/health'>/health</a></li>"
            "<li><a href='/series/FEDFUNDS'>/series/FEDFUNDS</a></li>"
            "</ul>"
        )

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
