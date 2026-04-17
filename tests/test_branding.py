"""Tests for the branding tokens module."""

from __future__ import annotations

import re

import pytest

from fred_dash import branding
from fred_dash.phillips import DECADE_ORDER


HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


@pytest.mark.parametrize(
    "name, value",
    [
        ("PRIMARY", branding.PRIMARY),
        ("PRIMARY_DEEP", branding.PRIMARY_DEEP),
        ("WARM_BRIDGE", branding.WARM_BRIDGE),
        ("TERTIARY", branding.TERTIARY),
        ("SECONDARY", branding.SECONDARY),
        ("SECONDARY_DEEP", branding.SECONDARY_DEEP),
        ("NEUTRAL_WARM", branding.NEUTRAL_WARM),
        ("TEXT_PRIMARY", branding.TEXT_PRIMARY),
        ("TEXT_MUTED", branding.TEXT_MUTED),
        ("TEXT_INVERSE", branding.TEXT_INVERSE),
        ("SURFACE_DEFAULT", branding.SURFACE_DEFAULT),
        ("SURFACE_NEUTRAL", branding.SURFACE_NEUTRAL),
        ("SURFACE_LIGHT", branding.SURFACE_LIGHT),
    ],
)
def test_colour_tokens_are_valid_hex(name: str, value: str):
    assert HEX_RE.match(value), f"{name}={value!r} is not a valid 6-digit hex"


def test_decade_ramp_has_one_colour_per_decade():
    assert set(branding.DECADE_COLORS.keys()) == set(DECADE_ORDER)
    assert len(branding.DECADE_COLORS) == 7


def test_decade_ramp_order_is_canonical():
    assert tuple(branding.DECADE_COLORS.keys()) == DECADE_ORDER


def test_decade_ramp_uses_only_brand_hex():
    brand_pool = {
        branding.PRIMARY,
        branding.PRIMARY_DEEP,
        branding.WARM_BRIDGE,
        branding.TERTIARY,
        branding.SECONDARY,
        branding.SECONDARY_DEEP,
        branding.NEUTRAL_WARM,
    }
    for decade, colour in branding.DECADE_COLORS.items():
        assert colour in brand_pool, f"{decade} uses {colour!r} which is not a brand token"


def test_google_fonts_url_includes_poppins_and_lora():
    url = branding.GOOGLE_FONTS_URL
    assert "Poppins" in url
    assert "Lora" in url


def test_wordmark_is_fintechco():
    assert branding.WORDMARK == "FinTechCo"


def test_heatmap_colorscale_anchors():
    scale = branding.HEATMAP_COLORSCALE
    assert len(scale) == 3
    stops = [entry[0] for entry in scale]
    assert stops == [0.0, 0.5, 1.0]
    # Negative end must be terracotta; positive end must be sage.
    assert scale[0][1] == branding.PRIMARY
    assert scale[-1][1] == branding.TERTIARY
