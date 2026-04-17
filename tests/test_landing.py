"""Tests for the simplified branded landing page renderer."""

from __future__ import annotations

from pathlib import Path

import pytest

from fred_dash import branding, landing


@pytest.fixture()
def rendered(tmp_path: Path) -> Path:
    return landing.render_landing(output_dir=tmp_path)


def test_render_writes_index_html(rendered: Path):
    assert rendered.name == "index.html"
    assert rendered.exists()
    assert rendered.stat().st_size > 1000


def test_wordmark_is_present(rendered: Path):
    body = rendered.read_text()
    assert branding.WORDMARK in body
    assert "FinTechCo" in body


def test_brand_colour_and_fonts_present(rendered: Path):
    body = rendered.read_text()
    assert branding.PRIMARY in body
    assert branding.SURFACE_DEFAULT in body
    assert "Poppins" in body
    assert "Lora" in body


def test_blank_body_when_no_dashboard(rendered: Path):
    """No iframe, no cards, no memo, no 'awaiting' chrome — just the wordmark."""
    body = rendered.read_text()
    assert "<iframe" not in body
    assert "FEDFUNDS" not in body
    assert "CPIAUCSL" not in body
    assert "UNRATE" not in body
    assert "Awaiting" not in body
    assert "Client executive summary" not in body


def test_dashboard_iframe_when_present(tmp_path: Path):
    (tmp_path / "dashboard.html").write_text("<html>dash</html>")
    path = landing.render_landing(output_dir=tmp_path)
    body = path.read_text()
    assert "<iframe" in body
    assert 'src="dashboard.html?ts=' in body


def test_simplified_landing_drops_legacy_cards(tmp_path: Path):
    """Even when a dashboard is present, the landing must not re-introduce
    FRED snapshot cards, tagline, or memo section."""
    (tmp_path / "dashboard.html").write_text("<html>dash</html>")
    (tmp_path / "executive_summary.md").write_text("# memo")
    path = landing.render_landing(output_dir=tmp_path)
    body = path.read_text()
    # Snapshot cards are gone.
    assert "card__series-id" not in body
    # Memo section is gone.
    assert "Client executive summary" not in body
    # Tagline is gone.
    assert branding.TAGLINE not in body
