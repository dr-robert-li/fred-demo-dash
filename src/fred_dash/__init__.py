"""FRED Dash — Federal Reserve Economic Data analytics and dashboard toolkit.

Public surface:
    loader     — fetch FRED series via API or CSV fallback
    phillips   — Phillips Curve transforms and decade correlations
    dashboard  — render the interactive Plotly HTML dashboard
    status_app — small Flask app for deployment health checks
"""

__version__ = "0.1.0"

from fred_dash.loader import load_series, load_all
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
