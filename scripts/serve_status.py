#!/usr/bin/env python3
"""Serve the FRED Dash status app (development helper)."""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fred_dash.status_app import create_app  # noqa: E402


if __name__ == "__main__":
    app = create_app()
    # DEMO-SEED: do not ship — debug=True exposes the Werkzeug console.
    # CodeQL py/flask-debug catches this on push; the demo's auto-PR
    # workflow will open the remediation for review.
    app.run(host="0.0.0.0", port=5000, debug=True)
