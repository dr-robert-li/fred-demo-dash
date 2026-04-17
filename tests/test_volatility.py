"""Tests for the Fed-policy → macro-volatility analysis module."""

from __future__ import annotations

import math

import pandas as pd

from fred_dash import volatility


def test_rolling_volatility_preserves_index(all_series):
    cpi = all_series["CPIAUCSL"]
    vol = volatility.rolling_volatility(cpi, window=24)
    assert isinstance(vol.index, pd.DatetimeIndex)
    assert vol.name == "CPIAUCSL_vol"
    assert len(vol) == len(cpi)


def test_fedfunds_changes_are_non_negative(all_series):
    changes = volatility.fedfunds_changes(all_series["FEDFUNDS"])
    assert (changes.dropna() >= 0).all()
    assert changes.name == "fedfunds_abs_change"


def test_policy_volatility_frame_columns(all_series):
    frame = volatility.policy_volatility_frame(
        all_series["CPIAUCSL"],
        all_series["UNRATE"],
        all_series["FEDFUNDS"],
    )
    assert {"fedfunds_abs_change", "inflation_vol", "unemployment_vol", "decade"} <= set(frame.columns)
    assert len(frame) > 100
    assert not frame.isna().any().any()


def test_policy_volatility_correlations_are_bounded(all_series):
    frame = volatility.policy_volatility_frame(
        all_series["CPIAUCSL"],
        all_series["UNRATE"],
        all_series["FEDFUNDS"],
    )
    table = volatility.policy_volatility_correlations(frame)
    assert not table.empty
    for col in ("r(|ΔFed|, infl_vol)", "r(|ΔFed|, unemp_vol)"):
        for value in table[col]:
            assert math.isfinite(value)
            assert -1.0 <= value <= 1.0


def test_summarise_findings_returns_string(all_series):
    frame = volatility.policy_volatility_frame(
        all_series["CPIAUCSL"],
        all_series["UNRATE"],
        all_series["FEDFUNDS"],
    )
    table = volatility.policy_volatility_correlations(frame)
    text = volatility.summarise_findings(table)
    assert isinstance(text, str)
    assert "r=" in text
