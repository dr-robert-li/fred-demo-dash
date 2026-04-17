#!/usr/bin/env python3
"""Thin shim so ``python scripts/serve_status.py`` works from a fresh clone."""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fred_dash.cli import serve_status  # noqa: E402


if __name__ == "__main__":
    sys.exit(serve_status(sys.argv[1:]))
