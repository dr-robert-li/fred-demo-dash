"""Single source of truth for visual branding across the project.

The tokens mirror the FinTechCo Claude Code v5 deck. Any downstream module
(Plotly dashboard, Flask status app, HTML landing page) imports from this
file so that a palette or typography change cascades consistently.

The constants are deliberately plain Python — no pydantic, no dataclasses —
so they can be interpolated into CSS strings, Plotly layout dicts, and
HTML templates without adaptation.
"""

from __future__ import annotations

# ── Brand wordmark ──────────────────────────────────────────────────────
# Rendered as a Poppins-SemiBold text mark in the landing header.
# There is no image asset — the mark is type.
WORDMARK: str = "FinTechCo"
TAGLINE: str = "Economic Analysis · Claude Code Demo"

# ── Core palette ────────────────────────────────────────────────────────
# Extracted from the v5 deck. Usage notes are the audit of where each
# token is applied on the slides and in this project.

PRIMARY: str = "#D97757"          # terracotta — accents, CTAs, 1960s decade
PRIMARY_DEEP: str = "#C85A3A"     # terracotta deep — 1970s decade
WARM_BRIDGE: str = "#8E6A3F"      # warm brown — 1980s decade
TERTIARY: str = "#788C5D"         # sage — IMPACT labels, 1990s decade
SECONDARY_DEEP: str = "#4A7AA8"   # deep blue — 2000s decade
SECONDARY: str = "#6A9BCC"        # blue — SOLUTION labels, 2010s decade
NEUTRAL_WARM: str = "#B0AEA5"     # warm grey — meta text, 2020s decade

TEXT_PRIMARY: str = "#141413"     # near-black, body + headings
TEXT_MUTED: str = "#B0AEA5"       # secondary text, footers
TEXT_INVERSE: str = "#FFFFFF"     # on coloured backgrounds

SURFACE_DEFAULT: str = "#FAF9F5"  # off-white page background
SURFACE_NEUTRAL: str = "#E8E6DC"  # pale wash divider / grid lines
SURFACE_LIGHT: str = "#FFFFFF"    # cards, iframe background

# ── Typography ──────────────────────────────────────────────────────────
# Poppins for headings, Lora for body, Georgia for code-like content.
# Loaded via a single Google Fonts URL in the landing template.

FONT_HEADING: str = "'Poppins', 'Helvetica Neue', Arial, sans-serif"
FONT_BODY: str = "'Lora', Georgia, 'Times New Roman', serif"
FONT_CODE: str = "'Georgia', 'Courier New', monospace"
FONT_LABEL: str = "'Arial', 'Helvetica', sans-serif"

GOOGLE_FONTS_URL: str = (
    "https://fonts.googleapis.com/css2?"
    "family=Poppins:wght@400;500;600;700&"
    "family=Lora:wght@400;500;600&"
    "display=swap"
)

# ── Decade colour ramp ──────────────────────────────────────────────────
# Seven values, brand-aligned. Consumed by Plotly traces and the heatmap.

DECADE_COLORS: dict[str, str] = {
    "1960s": PRIMARY,          # terracotta
    "1970s": PRIMARY_DEEP,     # terracotta deep
    "1980s": WARM_BRIDGE,      # warm brown bridge
    "1990s": TERTIARY,         # sage
    "2000s": SECONDARY_DEEP,   # blue deep
    "2010s": SECONDARY,        # blue
    "2020s": NEUTRAL_WARM,     # warm grey (now)
}

# ── Plotly-specific derived constants ───────────────────────────────────

PLOTLY_PAPER_BG: str = SURFACE_DEFAULT
PLOTLY_PLOT_BG: str = SURFACE_LIGHT
PLOTLY_GRID: str = SURFACE_NEUTRAL
PLOTLY_ZERO_LINE: str = NEUTRAL_WARM
PLOTLY_FONT_COLOR: str = TEXT_PRIMARY
PLOTLY_FONT_FAMILY: str = (
    "Poppins, Lora, Helvetica Neue, Arial, sans-serif"
)

# Diverging heatmap colorscale: terracotta (strong negative) → neutral
# (zero) → sage (strong positive). Mirrors the deck's IMPACT-vs-CHALLENGE
# encoding so colour-blind consumers still read the contrast correctly.
HEATMAP_COLORSCALE: list[list[float | str]] = [
    [0.0, PRIMARY],
    [0.5, SURFACE_DEFAULT],
    [1.0, TERTIARY],
]

# Recession shading for the time-series panel — terracotta at low opacity.
RECESSION_SHADE: str = "rgba(217, 119, 87, 0.12)"

# ── Public API ──────────────────────────────────────────────────────────

__all__ = [
    "WORDMARK",
    "TAGLINE",
    "PRIMARY",
    "PRIMARY_DEEP",
    "WARM_BRIDGE",
    "TERTIARY",
    "SECONDARY_DEEP",
    "SECONDARY",
    "NEUTRAL_WARM",
    "TEXT_PRIMARY",
    "TEXT_MUTED",
    "TEXT_INVERSE",
    "SURFACE_DEFAULT",
    "SURFACE_NEUTRAL",
    "SURFACE_LIGHT",
    "FONT_HEADING",
    "FONT_BODY",
    "FONT_CODE",
    "FONT_LABEL",
    "GOOGLE_FONTS_URL",
    "DECADE_COLORS",
    "PLOTLY_PAPER_BG",
    "PLOTLY_PLOT_BG",
    "PLOTLY_GRID",
    "PLOTLY_ZERO_LINE",
    "PLOTLY_FONT_COLOR",
    "PLOTLY_FONT_FAMILY",
    "HEATMAP_COLORSCALE",
    "RECESSION_SHADE",
]
