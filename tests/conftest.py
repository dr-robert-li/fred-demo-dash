"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

from fred_dash import loader


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def data_dir(repo_root: Path) -> Path:
    return repo_root / "data"


@pytest.fixture(scope="session")
def all_series(data_dir: Path) -> dict:
    return {
        sid: loader.load_from_csv(sid, data_dir=data_dir)
        for sid in loader.DEFAULT_SERIES
    }
