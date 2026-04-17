"""FRED Dash — Federal Reserve Economic Data analytics and dashboard toolkit.

Public surface:
    loader     — fetch FRED series via API or CSV fallback
    phillips   — Phillips Curve transforms and decade correlations
    dashboard  — render the interactive Plotly HTML dashboard
    status_app — small Flask app for deployment health checks

On import the package walks upward from the caller's working directory and
loads the first ``.env`` it finds. Existing environment variables are
preserved — anything already set in the shell wins over ``.env`` values.
This is how ``FRED_API_KEY`` reaches :func:`loader.load_series` without the
caller having to remember to ``source .env`` themselves.
"""

__version__ = "0.1.0"


def _autoload_dotenv() -> None:
    """Load the nearest ``.env`` on package import. Silent if unavailable."""
    try:
        from dotenv import find_dotenv, load_dotenv
    except ImportError:
        return
    path = find_dotenv(usecwd=True)
    if path:
        load_dotenv(path, override=False)


_autoload_dotenv()

from fred_dash.loader import load_series, load_all  # noqa: E402
from fred_dash.phillips import (
    yoy_inflation,
    assign_decade,
    decade_correlations,
    DECADE_ORDER,
)

__all__ = [
    "load_series",
    "load_all",
    "yoy_inflation",
    "assign_decade",
    "decade_correlations",
    "DECADE_ORDER",
    "__version__",
]
