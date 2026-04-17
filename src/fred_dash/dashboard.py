"""Interactive Plotly dashboard builder for the FRED analytics project.

Emits a single standalone ``dashboard.html`` file: three panels (Phillips
Curve scatter, Fed Funds vs Unemployment time series, decade correlation
heatmap) with a dark professional theme and FRED source citations.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from fred_dash.phillips import (
    DECADE_ORDER,
    build_phillips_frame,
    decade_correlations,
    regression_line,
)

DECADE_COLORS: dict[str, str] = {
    "1960s": "#E63946",
    "1970s": "#F4A261",
    "1980s": "#2A9D8F",
    "1990s": "#457B9D",
    "2000s": "#6A4C93",
    "2010s": "#1D3557",
    "2020s": "#A8DADC",
}

# Selected NBER recessions, for macro context shading.
NBER_RECESSIONS: tuple[tuple[str, str], ...] = (
    ("1973-11", "1975-03"),
    ("1980-01", "1980-07"),
    ("1981-07", "1982-11"),
    ("1990-07", "1991-03"),
    ("2001-03", "2001-11"),
    ("2007-12", "2009-06"),
    ("2020-02", "2020-04"),
)


def _add_phillips_panel(fig: go.Figure, frame: pd.DataFrame, row: int, col: int) -> None:
    correlations = decade_correlations(frame)
    for decade in DECADE_ORDER:
        sub = frame[frame["decade"] == decade]
        if len(sub) < 6:
            continue
        color = DECADE_COLORS.get(decade, "#888888")
        fig.add_trace(
            go.Scatter(
                x=sub["unemployment"],
                y=sub["inflation"],
                mode="markers",
                name=decade,
                marker=dict(color=color, size=4, opacity=0.7),
                legendgroup=decade,
                hovertemplate=(
                    f"<b>{decade}</b><br>Unemployment: %{{x:.1f}}%<br>"
                    "Inflation: %{y:.1f}%<extra></extra>"
                ),
            ),
            row=row,
            col=col,
        )
        x_range, y_range, r = regression_line(sub)
        fig.add_trace(
            go.Scatter(
                x=x_range,
                y=y_range,
                mode="lines",
                line=dict(color=color, width=1.5, dash="dot"),
                showlegend=False,
                legendgroup=decade,
                hovertemplate=f"{decade} trend (r={correlations.get(decade, r):.2f})<extra></extra>",
            ),
            row=row,
            col=col,
        )


def _add_timeseries_panel(
    fig: go.Figure,
    fedfunds: pd.Series,
    unrate: pd.Series,
    row: int,
    col: int,
) -> None:
    ff_monthly = fedfunds.resample("MS").mean()
    ts = pd.concat(
        [ff_monthly.rename("fedfunds"), unrate.rename("unemployment")],
        axis=1,
        sort=False,
    ).dropna()

    fig.add_trace(
        go.Scatter(
            x=ts.index,
            y=ts["fedfunds"],
            mode="lines",
            name="Fed Funds Rate",
            line=dict(color="#F4A261", width=1.5),
            hovertemplate="Fed Funds: %{y:.2f}%<extra></extra>",
        ),
        row=row,
        col=col,
    )
    fig.add_trace(
        go.Scatter(
            x=ts.index,
            y=ts["unemployment"],
            mode="lines",
            name="Unemployment Rate",
            line=dict(color="#A8DADC", width=1.5),
            hovertemplate="Unemployment: %{y:.2f}%<extra></extra>",
        ),
        row=row,
        col=col,
    )
    for start, end in NBER_RECESSIONS:
        fig.add_vrect(
            x0=start,
            x1=end,
            fillcolor="#FF6B6B",
            opacity=0.12,
            line_width=0,
            row=row,
            col=col,
        )


def _add_heatmap_panel(
    fig: go.Figure,
    frame: pd.DataFrame,
    fedfunds: pd.Series,
    row: int,
    col: int,
) -> None:
    ff_monthly = fedfunds.resample("MS").mean()
    heatmap_decades: list[str] = []
    matrix: list[list[float]] = []
    for decade in DECADE_ORDER:
        sub = frame[frame["decade"] == decade].copy()
        ff_sub = ff_monthly[
            ff_monthly.index.year.map(lambda y: f"{(y // 10) * 10}s") == decade
        ]
        merged = sub.join(ff_sub.rename("fedfunds"), how="inner").dropna()
        if len(merged) < 6:
            continue
        heatmap_decades.append(decade)
        matrix.append(
            [
                merged["inflation"].corr(merged["unemployment"]),
                merged["inflation"].corr(merged["fedfunds"]),
                merged["unemployment"].corr(merged["fedfunds"]),
            ]
        )
    if not matrix:
        return
    arr = np.array(matrix)
    fig.add_trace(
        go.Heatmap(
            z=arr,
            x=["Infl–Unemp", "Infl–FedFunds", "Unemp–FedFunds"],
            y=heatmap_decades,
            colorscale=[
                [0.0, "#E63946"],
                [0.5, "#1a1a2e"],
                [1.0, "#2A9D8F"],
            ],
            zmin=-1,
            zmax=1,
            text=np.round(arr, 2),
            texttemplate="%{text}",
            showscale=True,
            colorbar=dict(x=0.46, len=0.4, thickness=12, title="r"),
            hovertemplate="Decade: %{y}<br>Pair: %{x}<br>Correlation: %{z:.2f}<extra></extra>",
        ),
        row=row,
        col=col,
    )


def build_dashboard(
    cpi: pd.Series,
    unrate: pd.Series,
    fedfunds: pd.Series,
    *,
    output_path: str | Path = "output/dashboard.html",
    title: str = "FRED Economic Analysis Dashboard — Phillips Curve & Macro Indicators",
) -> Path:
    """Compose the three-panel dashboard and write it to ``output_path``."""
    frame = build_phillips_frame(cpi, unrate)

    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=[
            "Phillips Curve: Inflation vs Unemployment by Decade",
            "Federal Funds Rate vs Unemployment Rate (1960–present)",
            "Decade Correlation Heatmap (Inflation, Unemployment, Fed Funds)",
            "",
        ],
        specs=[
            [{"type": "scatter"}, {"type": "scatter"}],
            [{"type": "heatmap"}, {"type": "scatter"}],
        ],
        row_heights=[0.55, 0.45],
        horizontal_spacing=0.08,
        vertical_spacing=0.12,
    )

    _add_phillips_panel(fig, frame, row=1, col=1)
    _add_timeseries_panel(fig, fedfunds, unrate, row=1, col=2)
    _add_heatmap_panel(fig, frame, fedfunds, row=2, col=1)

    fig.update_layout(
        title=dict(text=title, font=dict(size=20, color="#FFFFFF"), x=0.5),
        paper_bgcolor="#0d1117",
        plot_bgcolor="#161b22",
        font=dict(color="#C9D1D9", family="Inter, Arial, sans-serif"),
        legend=dict(
            bgcolor="#161b22",
            bordercolor="#30363D",
            borderwidth=1,
            font=dict(size=11),
        ),
        height=900,
        annotations=[
            dict(
                text=(
                    "Sources: Federal Reserve Bank of St. Louis (FRED) — "
                    "FEDFUNDS | CPIAUCSL | UNRATE | Recession shading: NBER"
                ),
                xref="paper",
                yref="paper",
                x=0.5,
                y=-0.055,
                showarrow=False,
                xanchor="center",
                font=dict(size=9, color="#6E7681"),
            ),
        ],
        margin=dict(t=80, b=70, l=50, r=50),
    )
    fig.update_xaxes(gridcolor="#21262D", zerolinecolor="#30363D")
    fig.update_yaxes(gridcolor="#21262D", zerolinecolor="#30363D")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(out, include_plotlyjs="cdn")
    return out
