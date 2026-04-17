"""Tests for the CSV fallback loader."""

from __future__ import annotations

import os

import pandas as pd
import pytest

from fred_dash import loader


def test_default_series_are_defined():
    assert loader.DEFAULT_SERIES == ("FEDFUNDS", "CPIAUCSL", "UNRATE")


def test_load_from_csv_returns_named_series(data_dir):
    fedfunds = loader.load_from_csv("FEDFUNDS", data_dir=data_dir)
    assert isinstance(fedfunds, pd.Series)
    assert fedfunds.name == "FEDFUNDS"
    assert len(fedfunds) > 100
    assert isinstance(fedfunds.index, pd.DatetimeIndex)


def test_load_from_csv_missing(tmp_path):
    with pytest.raises(FileNotFoundError):
        loader.load_from_csv("DOES_NOT_EXIST", data_dir=tmp_path)


def test_load_all_returns_every_series(all_series):
    assert set(all_series.keys()) == set(loader.DEFAULT_SERIES)
    for sid, series in all_series.items():
        assert series.name == sid
        assert len(series) > 0


def test_source_label_mentions_fred():
    assert "FRED" in loader.source_label(using_api=False)
    assert "FRED" in loader.source_label(using_api=True)


def test_live_check_reports_missing_key(monkeypatch):
    monkeypatch.delenv("FRED_API_KEY", raising=False)
    ok, msg = loader.live_check()
    assert ok is False
    assert isinstance(msg, str)
    assert "FRED_API_KEY" in msg
    assert "CSV fallback" in msg


def test_live_check_surfaces_exception_details(monkeypatch):
    # Force a failure by pointing at a known-bad key; we only need the
    # exception-surfacing behaviour, not the API itself.
    monkeypatch.setenv("FRED_API_KEY", "deliberately-invalid-key")

    def _boom(series_id: str, start: str = loader.DEFAULT_START) -> pd.Series:
        raise RuntimeError("simulated FRED failure")

    monkeypatch.setattr(loader, "load_from_api", _boom)
    ok, msg = loader.live_check()
    assert ok is False
    assert isinstance(msg, str)
    assert "RuntimeError" in msg
    assert "simulated FRED failure" in msg
    assert "fall back to csv" in msg.lower()
