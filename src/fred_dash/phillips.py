"""Phillips Curve transforms and decade-level correlation analysis.

The Phillips Curve describes the historical inverse relationship between
inflation and unemployment. We compute year-over-year inflation from CPI,
align it with the monthly unemployment series, then segment by decade to
measure how the correlation has shifted.
"""

from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd

DECADE_ORDER: tuple[str, ...] = (
    "1960s",
    "1970s",
    "1980s",
    "1990s",
    "2000s",
    "2010s",
    "2020s",
)

# Minimum observations required before a decade is included in correlation
# reporting. Six months is the practical lower bound for a meaningful
# Pearson correlation on noisy macro data.
MIN_OBSERVATIONS_PER_DECADE = 6


def yoy_inflation(cpi: pd.Series) -> pd.Series:
    """Compute year-over-year inflation (%) from a monthly CPI level series.

    ``cpi`` is an absolute price-index level. The Phillips Curve expects a
    rate of change, so we take the 12-month percentage change.
    """
    if not isinstance(cpi.index, pd.DatetimeIndex):
        cpi = cpi.copy()
        cpi.index = pd.to_datetime(cpi.index)
    inflation = cpi.pct_change(12) * 100
    inflation.name = "inflation_yoy"
    return inflation


def assign_decade(dt_index: pd.DatetimeIndex) -> pd.Series:
    """Map each timestamp to a decade label like ``"1980s"``."""
    years = pd.Series(dt_index.year, index=dt_index)
    decades = (years // 10) * 10
    return decades.astype(str) + "s"


def build_phillips_frame(cpi: pd.Series, unrate: pd.Series) -> pd.DataFrame:
    """Return a clean frame of (inflation, unemployment, decade) rows."""
    inflation = yoy_inflation(cpi)
    df = pd.concat([inflation.rename("inflation"), unrate.rename("unemployment")], axis=1)
    df = df.dropna()
    df.index = pd.to_datetime(df.index)
    df["decade"] = assign_decade(df.index).values
    return df[df["decade"].isin(DECADE_ORDER)].copy()


def decade_correlations(
    frame: pd.DataFrame,
    decades: Iterable[str] = DECADE_ORDER,
    min_observations: int = MIN_OBSERVATIONS_PER_DECADE,
) -> dict[str, float]:
    """Pearson correlation between inflation and unemployment, per decade."""
    out: dict[str, float] = {}
    for decade in decades:
        sub = frame[frame["decade"] == decade]
        if len(sub) < min_observations:
            continue
        corr = sub["inflation"].corr(sub["unemployment"])
        if pd.isna(corr):
            continue
        out[decade] = float(corr)
    return out


def interpret_correlation(corr: float) -> str:
    """Label a correlation coefficient with its Phillips-Curve interpretation."""
    if corr < -0.4:
        return "Strong inverse (classic Phillips)"
    if corr < 0:
        return "Weak inverse"
    if corr < 0.4:
        return "Weak positive (curve flattening)"
    return "Positive (curve broken)"


def correlation_table(correlations: dict[str, float]) -> pd.DataFrame:
    """Render the correlation dict as a tidy DataFrame for logging/tests."""
    rows = [
        {
            "decade": decade,
            "correlation": round(corr, 3),
            "interpretation": interpret_correlation(corr),
        }
        for decade, corr in correlations.items()
    ]
    return pd.DataFrame(rows, columns=["decade", "correlation", "interpretation"])


def regression_line(sub: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, float]:
    """Return (x_range, y_range, r) for a scatter regression overlay."""
    from scipy import stats

    slope, intercept, r, _, _ = stats.linregress(sub["unemployment"], sub["inflation"])
    x_range = np.linspace(sub["unemployment"].min(), sub["unemployment"].max(), 50)
    y_range = slope * x_range + intercept
    return x_range, y_range, float(r)
