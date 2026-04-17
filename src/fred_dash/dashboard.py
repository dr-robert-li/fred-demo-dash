"""Interactive Plotly dashboard builder for the FRED analytics project.

Emits a single standalone ``dashboard.html`` file with four panels:

    1. Phillips Curve scatter, by decade, with per-decade regression lines
       — answers the first demo question (flattening of the Phillips Curve).
    2. Fed Funds Rate vs Unemployment Rate time series, NBER recession
       shading for macro context.
    3. Decade × variable correlation heatmap for quick structural-break
       comparison across (inflation, unemployment, fed funds).
    4. Federal Reserve policy action vs macro volatility scatter — answers
       the second demo question (can we quantify how Fed policy changes
       impact market volatility).

Styled with a dark professional theme and FRED source citations throughout.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from fred_dash import branding
from fred_dash.phillips import (
    DECADE_ORDER,
    build_phillips_frame,
    decade_correlations,
    regression_line,
)
from fred_dash.volatility import (
    policy_volatility_correlations,
    policy_volatility_frame,
    summarise_findings,
)

# Brand-aligned decade ramp lives in branding.DECADE_COLORS; re-export
# the local alias for readability inside this module.
DECADE_COLORS: dict[str, str] = branding.DECADE_COLORS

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
                line=dict(color=color, width=2.2, shape="spline", smoothing=0.8),
                showlegend=False,
                legendgroup=decade,
                hovertemplate=f"{decade} fit (r={correlations.get(decade, r):.2f})<extra></extra>",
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
            line=dict(color=branding.PRIMARY, width=1.5),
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
            line=dict(color=branding.SECONDARY, width=1.5),
            hovertemplate="Unemployment: %{y:.2f}%<extra></extra>",
        ),
        row=row,
        col=col,
    )
    for start, end in NBER_RECESSIONS:
        fig.add_vrect(
            x0=start,
            x1=end,
            fillcolor=branding.RECESSION_SHADE,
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
            colorscale=branding.HEATMAP_COLORSCALE,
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


def _add_policy_volatility_panel(
    fig: go.Figure,
    cpi: pd.Series,
    unrate: pd.Series,
    fedfunds: pd.Series,
    row: int,
    col: int,
) -> str:
    """Scatter |ΔFedFunds| against inflation volatility, coloured by decade.

    Returns a short text summary the caller can surface as an annotation.
    """
    frame = policy_volatility_frame(cpi, unrate, fedfunds)
    for decade in DECADE_ORDER:
        sub = frame[frame["decade"] == decade]
        if len(sub) < 12:
            continue
        color = DECADE_COLORS.get(decade, "#888888")
        fig.add_trace(
            go.Scatter(
                x=sub["fedfunds_abs_change"],
                y=sub["inflation_vol"],
                mode="markers",
                name=decade,
                marker=dict(color=color, size=4, opacity=0.65),
                legendgroup=decade,
                showlegend=False,
                hovertemplate=(
                    f"<b>{decade}</b><br>|ΔFed|: %{{x:.2f}} pp<br>"
                    "Infl vol (σ): %{y:.2f}<extra></extra>"
                ),
            ),
            row=row,
            col=col,
        )
    table = policy_volatility_correlations(frame)
    return summarise_findings(table)


def build_dashboard(
    cpi: pd.Series,
    unrate: pd.Series,
    fedfunds: pd.Series,
    *,
    output_path: str | Path = "output/dashboard.html",
    title: str = "FRED Economic Analysis Dashboard — Phillips Curve & Macro Volatility",
) -> Path:
    """Compose the four-panel dashboard and write it to ``output_path``."""
    frame = build_phillips_frame(cpi, unrate)

    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=[
            "Phillips Curve: Inflation vs Unemployment by Decade",
            "Federal Funds Rate vs Unemployment Rate (1960–present)",
            "Decade Correlation Heatmap (Inflation, Unemployment, Fed Funds)",
            "Fed Policy Action (|ΔFed|) vs Inflation Volatility",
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
    vol_summary = _add_policy_volatility_panel(fig, cpi, unrate, fedfunds, row=2, col=2)

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=20, color=branding.TEXT_PRIMARY, family=branding.PLOTLY_FONT_FAMILY),
            x=0.5,
        ),
        paper_bgcolor=branding.PLOTLY_PAPER_BG,
        plot_bgcolor=branding.PLOTLY_PLOT_BG,
        font=dict(color=branding.PLOTLY_FONT_COLOR, family=branding.PLOTLY_FONT_FAMILY),
        legend=dict(
            bgcolor=branding.SURFACE_LIGHT,
            bordercolor=branding.SURFACE_NEUTRAL,
            borderwidth=1,
            font=dict(size=11, color=branding.TEXT_PRIMARY),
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
                font=dict(size=9, color=branding.TEXT_MUTED),
            ),
            dict(
                text=vol_summary,
                xref="paper",
                yref="paper",
                x=0.98,
                y=0.02,
                showarrow=False,
                xanchor="right",
                font=dict(size=10, color=branding.TEXT_PRIMARY),
                bgcolor="rgba(250, 249, 245, 0.92)",
                bordercolor=branding.SURFACE_NEUTRAL,
                borderwidth=1,
            ),
        ],
        margin=dict(t=80, b=70, l=50, r=50),
    )
    fig.update_xaxes(
        gridcolor=branding.PLOTLY_GRID,
        zerolinecolor=branding.PLOTLY_ZERO_LINE,
        color=branding.TEXT_PRIMARY,
    )
    fig.update_yaxes(
        gridcolor=branding.PLOTLY_GRID,
        zerolinecolor=branding.PLOTLY_ZERO_LINE,
        color=branding.TEXT_PRIMARY,
    )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(out, include_plotlyjs="cdn")
    return out


def build_phillips_chart(
    cpi: pd.Series,
    unrate: pd.Series,
    *,
    output_path: str | Path = "output/dashboard.html",
    title: str = "Phillips Curve — inflation vs unemployment, by decade",
) -> Path:
    """Render the single-panel Phillips-Curve scatter.

    This is the canonical chart for the simplified demo arc: one question
    ("show me the flattening of the Phillips Curve"), one chart, no
    supporting panels. Reuses :func:`_add_phillips_panel` so the point
    colours, regression overlays, and decade semantics stay identical to
    the four-panel dashboard.
    """
    frame = build_phillips_frame(cpi, unrate)

    fig = make_subplots(rows=1, cols=1)
    _add_phillips_panel(fig, frame, row=1, col=1)

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=22, color=branding.TEXT_PRIMARY, family=branding.PLOTLY_FONT_FAMILY),
            x=0.5,
        ),
        paper_bgcolor=branding.PLOTLY_PAPER_BG,
        plot_bgcolor=branding.PLOTLY_PLOT_BG,
        font=dict(color=branding.PLOTLY_FONT_COLOR, family=branding.PLOTLY_FONT_FAMILY),
        legend=dict(
            bgcolor=branding.SURFACE_LIGHT,
            bordercolor=branding.SURFACE_NEUTRAL,
            borderwidth=1,
            font=dict(size=11, color=branding.TEXT_PRIMARY),
            title=dict(text="Decade"),
        ),
        height=640,
        margin=dict(t=80, b=70, l=60, r=40),
        annotations=[
            dict(
                text="Source: Federal Reserve Bank of St. Louis (FRED) — CPIAUCSL, UNRATE",
                xref="paper",
                yref="paper",
                x=0.5,
                y=-0.14,
                showarrow=False,
                xanchor="center",
                font=dict(size=10, color=branding.TEXT_MUTED),
            ),
        ],
    )
    fig.update_xaxes(
        title_text="Unemployment rate (%)",
        gridcolor=branding.PLOTLY_GRID,
        zerolinecolor=branding.PLOTLY_ZERO_LINE,
        color=branding.TEXT_PRIMARY,
    )
    fig.update_yaxes(
        title_text="Year-over-year inflation (%)",
        gridcolor=branding.PLOTLY_GRID,
        zerolinecolor=branding.PLOTLY_ZERO_LINE,
        color=branding.TEXT_PRIMARY,
    )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(out, include_plotlyjs="cdn")
    return out
