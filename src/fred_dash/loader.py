"""FRED data loader with API-first, CSV-fallback behaviour.

If ``FRED_API_KEY`` is set in the environment, series are fetched live from the
Federal Reserve's FRED API. Otherwise we fall back to the bundled CSVs in
``data/``. The CSV format matches what FRED emits from its download button:

    observation_date,<SERIES_ID>
    1960-01-01,4.040
    ...
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

import pandas as pd

log = logging.getLogger(__name__)

DEFAULT_SERIES = ("FEDFUNDS", "CPIAUCSL", "UNRATE")
DEFAULT_START = "1960-01-01"


def _project_root() -> Path:
    """Return the repo root regardless of where code is invoked from."""
    return Path(__file__).resolve().parents[2]


def _csv_path(series_id: str, data_dir: Path | None = None) -> Path:
    root = data_dir or (_project_root() / "data")
    return root / f"{series_id}.csv"


def load_from_csv(series_id: str, data_dir: Path | None = None) -> pd.Series:
    """Load a FRED series from the bundled CSV fallback."""
    path = _csv_path(series_id, data_dir)
    if not path.exists():
        raise FileNotFoundError(
            f"Fallback CSV not found for {series_id} at {path}. "
            "Either set FRED_API_KEY or place the CSV under data/."
        )
    series = (
        pd.read_csv(path, index_col=0, parse_dates=True)
        .squeeze("columns")
        .rename(series_id)
    )
    series.index.name = "observation_date"
    return series


def load_from_api(series_id: str, start: str = DEFAULT_START) -> pd.Series:
    """Load a FRED series from the live API. Requires ``FRED_API_KEY``."""
    api_key = os.environ.get("FRED_API_KEY")
    if not api_key:
        raise RuntimeError("FRED_API_KEY is not set in environment")
    from fredapi import Fred  # local import keeps tests fast

    fred = Fred(api_key=api_key)
    series = fred.get_series(series_id, observation_start=start).rename(series_id)
    series.index.name = "observation_date"
    return series


def load_series(
    series_id: str,
    start: str = DEFAULT_START,
    *,
    prefer_api: bool = True,
    data_dir: Path | None = None,
) -> pd.Series:
    """Load a single series with API-first, CSV-fallback semantics.

    Any network failure falls through to the CSV cache so a demo never fails
    mid-run.
    """
    if prefer_api and os.environ.get("FRED_API_KEY"):
        try:
            return load_from_api(series_id, start=start)
        except Exception as exc:  # pragma: no cover - network
            # Sanitise before logging so newline-style log-injection is impossible.
            safe_sid = "".join(ch for ch in series_id if ch.isalnum() or ch in "._-")
            # Promote to ERROR with the exception class + message so the
            # presenter can see WHY the live API failed. Still fall back
            # to CSV so the demo survives.
            log.error(
                "FRED API fetch failed for %s (%s: %s). Falling back to CSV.",
                safe_sid,
                type(exc).__name__,
                str(exc)[:200],
            )
    return load_from_csv(series_id, data_dir=data_dir)


def live_check(series_id: str = "FEDFUNDS") -> tuple[bool, str]:
    """Surface the live-FRED status as (is_live, human_message).

    Used by the setup skill's preflight smoke check so the presenter
    learns *before* airtime whether they'll be rendering from the live
    API or the bundled CSV cache.
    """
    if not os.environ.get("FRED_API_KEY"):
        return False, "FRED_API_KEY not set — CSV fallback in use."
    try:
        series = load_from_api(series_id)
        latest_date = series.index[-1]
        if not isinstance(latest_date, pd.Timestamp):
            latest_date = pd.to_datetime(latest_date)
        return True, (
            f"Live FRED API OK — {series_id} has {len(series)} obs, "
            f"latest {latest_date.date()} = {float(series.iloc[-1]):.3f}."
        )
    except Exception as exc:
        return False, (
            f"FRED_API_KEY is set but the live fetch failed: "
            f"{type(exc).__name__}: {str(exc)[:200]}. "
            "Demo will fall back to CSV."
        )


def load_all(
    series_ids: tuple[str, ...] = DEFAULT_SERIES,
    start: str = DEFAULT_START,
    *,
    prefer_api: bool = True,
    data_dir: Path | None = None,
) -> dict[str, pd.Series]:
    """Load every series and return a dict keyed by series ID."""
    return {
        sid: load_series(sid, start=start, prefer_api=prefer_api, data_dir=data_dir)
        for sid in series_ids
    }


def source_label(using_api: bool | None = None) -> str:
    """Return a presentation-ready source citation for charts."""
    if using_api is None:
        using_api = bool(os.environ.get("FRED_API_KEY"))
    suffix = "live FRED API" if using_api else "bundled CSV cache"
    return f"Source: Federal Reserve Bank of St. Louis (FRED) — {suffix}"
