#!/usr/bin/env python3
"""Thin shim so ``python scripts/build_dashboard.py`` works from a fresh clone."""

from __future__ import annotations

import pathlib
import sys

# Make ``src/`` importable without requiring an editable install.
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fred_dash.cli import build_dashboard  # noqa: E402


if __name__ == "__main__":
    sys.exit(build_dashboard(sys.argv[1:]))
