"""Federal-Reserve-policy impact on macroeconomic volatility.

This module quantifies the second demo question:

    "How do Federal Reserve policy changes historically impact market
     volatility, and can we quantify these relationships?"

We don't have an asset-price volatility series in the bundled data, so we
proxy *market-relevant* macro volatility with:

    • inflation_volatility    — rolling stddev of YoY inflation (from CPI)
    • unemployment_volatility — rolling stddev of the unemployment rate

And we represent Fed policy action as the *absolute* first-difference of
the Federal Funds Rate — i.e. how aggressively the Fed is moving, regardless
of direction.

For each decade we report two Pearson correlations:

    r(|ΔFedFunds|, inflation_volatility)
    r(|ΔFedFunds|, unemployment_volatility)

Positive, statistically meaningful correlations support the interpretation
that aggressive rate cycles coincide with elevated macro volatility; near-zero
values indicate the Fed is reacting to (rather than driving) volatility.
"""

from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd

from fred_dash.phillips import DECADE_ORDER, assign_decade, yoy_inflation

DEFAULT_WINDOW = 24  # rolling window in months


def rolling_volatility(series: pd.Series, window: int = DEFAULT_WINDOW) -> pd.Series:
    """Return a rolling-stddev series with the original series name preserved."""
    if not isinstance(series.index, pd.DatetimeIndex):
        series = series.copy()
        series.index = pd.to_datetime(series.index)
    rolled = series.rolling(window=window, min_periods=max(6, window // 4)).std()
    rolled.name = f"{series.name}_vol" if series.name else "volatility"
    return rolled


def fedfunds_changes(fedfunds: pd.Series) -> pd.Series:
    """Absolute month-over-month change in the Fed Funds Rate."""
    ff = fedfunds.resample("MS").mean() if not fedfunds.index.freqstr else fedfunds
    changes = ff.diff().abs()
    changes.name = "fedfunds_abs_change"
    return changes


def policy_volatility_frame(
    cpi: pd.Series,
    unrate: pd.Series,
    fedfunds: pd.Series,
    *,
    window: int = DEFAULT_WINDOW,
) -> pd.DataFrame:
    """Return a decade-tagged frame of policy actions and macro volatilities."""
    inflation = yoy_inflation(cpi)
    infl_vol = rolling_volatility(inflation, window=window).rename("inflation_vol")
    unrate_vol = rolling_volatility(unrate, window=window).rename("unemployment_vol")
    ff_monthly = fedfunds.resample("MS").mean()
    dff = fedfunds_changes(ff_monthly)

    df = pd.concat([dff, infl_vol, unrate_vol], axis=1, sort=False).dropna()
    df.index = pd.to_datetime(df.index)
    df["decade"] = assign_decade(df.index).values
    return df[df["decade"].isin(DECADE_ORDER)].copy()


def policy_volatility_correlations(
    frame: pd.DataFrame,
    decades: Iterable[str] = DECADE_ORDER,
    min_observations: int = 12,
) -> pd.DataFrame:
    """Tabulate per-decade correlations between |ΔFed| and macro volatilities."""
    rows = []
    for decade in decades:
        sub = frame[frame["decade"] == decade]
        if len(sub) < min_observations:
            continue
        r_infl = sub["fedfunds_abs_change"].corr(sub["inflation_vol"])
        r_unemp = sub["fedfunds_abs_change"].corr(sub["unemployment_vol"])
        if pd.isna(r_infl) or pd.isna(r_unemp):
            continue
        rows.append(
            {
                "decade": decade,
                "r(|ΔFed|, infl_vol)": round(float(r_infl), 3),
                "r(|ΔFed|, unemp_vol)": round(float(r_unemp), 3),
                "avg_|ΔFed|_pp": round(float(sub["fedfunds_abs_change"].mean()), 3),
                "avg_infl_vol_pp": round(float(sub["inflation_vol"].mean()), 3),
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "decade",
            "r(|ΔFed|, infl_vol)",
            "r(|ΔFed|, unemp_vol)",
            "avg_|ΔFed|_pp",
            "avg_infl_vol_pp",
        ],
    )


def summarise_findings(table: pd.DataFrame) -> str:
    """Short text summary the dashboard can embed as an annotation."""
    if table.empty:
        return "Not enough data to quantify the Fed-policy → volatility relationship."
    peak = table.loc[table["r(|ΔFed|, infl_vol)"].idxmax()]
    trough = table.loc[table["r(|ΔFed|, infl_vol)"].idxmin()]
    return (
        f"Fed policy action co-moves most with inflation volatility in the "
        f"{peak['decade']} (r={peak['r(|ΔFed|, infl_vol)']:+.2f}) and least in "
        f"the {trough['decade']} (r={trough['r(|ΔFed|, infl_vol)']:+.2f})."
    )


def align_long(frame: pd.DataFrame) -> pd.DataFrame:
    """Melt the policy/volatility frame into a scatter-ready long format.

    Returns columns: ``date``, ``decade``, ``fedfunds_abs_change``,
    ``macro_vol_type`` (one of ``inflation``/``unemployment``), ``macro_vol``.
    """
    tidy = frame.reset_index().rename(columns={"index": "date"})
    out = pd.concat(
        [
            tidy[["date", "decade", "fedfunds_abs_change", "inflation_vol"]]
            .rename(columns={"inflation_vol": "macro_vol"})
            .assign(macro_vol_type="inflation"),
            tidy[["date", "decade", "fedfunds_abs_change", "unemployment_vol"]]
            .rename(columns={"unemployment_vol": "macro_vol"})
            .assign(macro_vol_type="unemployment"),
        ],
        ignore_index=True,
    )
    # Guard against any rogue NaNs from the reshape.
    return out.dropna(subset=["fedfunds_abs_change", "macro_vol"]).reset_index(drop=True)


__all__ = [
    "DEFAULT_WINDOW",
    "rolling_volatility",
    "fedfunds_changes",
    "policy_volatility_frame",
    "policy_volatility_correlations",
    "summarise_findings",
    "align_long",
]
