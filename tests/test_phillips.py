"""Tests for Phillips-Curve transforms.

These are the tests the planted demo bug is designed to trip — the
``decade_correlations`` function must return finite values for each
decade that has enough observations, and the 1970s must show the
classic inverse Phillips relationship.
"""

from __future__ import annotations

import math

import pandas as pd

from fred_dash import phillips


def test_decade_order_is_contiguous():
    for prev, curr in zip(phillips.DECADE_ORDER, phillips.DECADE_ORDER[1:]):
        assert int(curr[:4]) - int(prev[:4]) == 10


def test_yoy_inflation_uses_12_month_change(all_series):
    cpi = all_series["CPIAUCSL"]
    inflation = phillips.yoy_inflation(cpi)
    # 12-month % change means the first 12 observations must be NaN.
    assert inflation.iloc[:12].isna().all()
    assert not inflation.iloc[12:].isna().all()
    # Should be named so downstream joins have a stable column.
    assert inflation.name == "inflation_yoy"


def test_build_phillips_frame_has_required_columns(all_series):
    frame = phillips.build_phillips_frame(all_series["CPIAUCSL"], all_series["UNRATE"])
    assert set(frame.columns) == {"inflation", "unemployment", "decade"}
    assert len(frame) > 100
    assert frame["decade"].isin(phillips.DECADE_ORDER).all()


def test_decade_correlations_returns_finite_values(all_series):
    frame = phillips.build_phillips_frame(all_series["CPIAUCSL"], all_series["UNRATE"])
    corrs = phillips.decade_correlations(frame)
    assert corrs, "Expected at least one decade with a correlation"
    for decade, value in corrs.items():
        assert decade in phillips.DECADE_ORDER
        assert math.isfinite(value), f"Correlation for {decade} was not finite"
        assert -1.0 <= value <= 1.0


def test_1960s_shows_classic_phillips_relationship(all_series):
    """The 1960s is the canonical "classic Phillips Curve" decade.

    Monthly YoY inflation vs unemployment should show a strong inverse
    relationship (r < -0.4). This is the single most important empirical
    anchor of the demo's narrative — if this regresses, something upstream
    (CPI differencing, decade assignment, date parsing) is wrong.
    """
    frame = phillips.build_phillips_frame(all_series["CPIAUCSL"], all_series["UNRATE"])
    corrs = phillips.decade_correlations(frame)
    assert "1960s" in corrs
    assert corrs["1960s"] < -0.4, (
        f"Expected a strong inverse Phillips relationship in the 1960s but got "
        f"r={corrs['1960s']:.3f}"
    )


def test_curve_has_flattened_since_1980s(all_series):
    """The 1960s correlation must be more negative than the 2010s correlation.

    This is the headline empirical finding of the demo: the Phillips Curve
    has flattened. The 1960s r should be strongly negative while the 2010s
    r should be near zero or positive.
    """
    frame = phillips.build_phillips_frame(all_series["CPIAUCSL"], all_series["UNRATE"])
    corrs = phillips.decade_correlations(frame)
    assert corrs["1960s"] < corrs.get("2010s", 0)


def test_correlation_table_schema(all_series):
    frame = phillips.build_phillips_frame(all_series["CPIAUCSL"], all_series["UNRATE"])
    corrs = phillips.decade_correlations(frame)
    table = phillips.correlation_table(corrs)
    assert list(table.columns) == ["decade", "correlation", "interpretation"]
    assert len(table) == len(corrs)


def test_interpret_correlation_bands():
    assert "classic" in phillips.interpret_correlation(-0.9).lower()
    assert "flattening" in phillips.interpret_correlation(0.1).lower()
    assert "broken" in phillips.interpret_correlation(0.8).lower()
