"""Console entry points — used by pyproject.toml scripts and by the demo."""

from __future__ import annotations

import argparse
import sys

from pathlib import Path

from fred_dash.dashboard import build_dashboard as _build_dashboard
from fred_dash.dashboard import build_phillips_chart as _build_phillips_chart
from fred_dash.landing import render_landing as _render_landing
from fred_dash.loader import load_all
from fred_dash.status_app import run as _run_status


def build_dashboard(argv: list[str] | None = None) -> int:
    """Build the Plotly dashboard from source data."""
    parser = argparse.ArgumentParser(description="Render the FRED dashboard")
    parser.add_argument(
        "--output",
        default="output/dashboard.html",
        help="Where to write the dashboard HTML (default: output/dashboard.html)",
    )
    parser.add_argument(
        "--no-api",
        action="store_true",
        help="Skip the live FRED API and use bundled CSVs only",
    )
    parser.add_argument(
        "--no-landing",
        action="store_true",
        help="Skip re-rendering the landing page after the dashboard is written",
    )
    parser.add_argument(
        "--phillips-only",
        action="store_true",
        help=(
            "Render only the single-panel Phillips Curve scatter — the "
            "canonical chart for the simplified demo. Default renders the "
            "full four-panel dashboard."
        ),
    )
    args = parser.parse_args(argv)

    data = load_all(prefer_api=not args.no_api)
    if args.phillips_only:
        path = _build_phillips_chart(
            cpi=data["CPIAUCSL"],
            unrate=data["UNRATE"],
            output_path=args.output,
        )
    else:
        path = _build_dashboard(
            cpi=data["CPIAUCSL"],
            unrate=data["UNRATE"],
            fedfunds=data["FEDFUNDS"],
            output_path=args.output,
        )
    print(f"Dashboard written to {path}")

    # Keep the live-view landing in sync with the freshly-built dashboard.
    # The cache-buster in the iframe src depends on dashboard.html's mtime,
    # so a re-render after every build is essential for the browser to
    # pick up the new chart.
    if not args.no_landing:
        landing_path = _render_landing(
            output_dir=Path(args.output).parent,
            series=data,
        )
        print(f"Landing re-rendered: {landing_path}")
    return 0


def serve_status(argv: list[str] | None = None) -> int:
    """Serve the Flask status endpoints."""
    parser = argparse.ArgumentParser(description="Serve the FRED Dash status app")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable Flask debug mode (development only — never use in production)",
    )
    args = parser.parse_args(argv)

    _run_status(host=args.host, port=args.port, debug=args.debug)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(build_dashboard())
