"""Tests for the branded landing page renderer."""

from __future__ import annotations

from pathlib import Path

import pytest

from fred_dash import branding, landing


@pytest.fixture()
def rendered(tmp_path: Path, all_series) -> Path:
    return landing.render_landing(output_dir=tmp_path, series=all_series)


def test_render_writes_index_html(rendered: Path):
    assert rendered.name == "index.html"
    assert rendered.exists()
    assert rendered.stat().st_size > 1500


def test_contains_series_ids_and_wordmark(rendered: Path):
    body = rendered.read_text()
    for needle in ("FinTechCo", "FEDFUNDS", "CPIAUCSL", "UNRATE", branding.TAGLINE):
        assert needle in body, f"{needle!r} missing from landing"


def test_uses_brand_colour_and_fonts(rendered: Path):
    body = rendered.read_text()
    assert branding.PRIMARY in body
    assert branding.SURFACE_DEFAULT in body
    assert "Poppins" in body
    assert "Lora" in body


def test_dashboard_placeholder_when_missing(rendered: Path):
    body = rendered.read_text()
    assert "Awaiting analysis" in body
    assert "<iframe" not in body


def test_dashboard_iframe_when_present(tmp_path: Path, all_series):
    (tmp_path / "dashboard.html").write_text("<html>dash</html>")
    path = landing.render_landing(output_dir=tmp_path, series=all_series)
    body = path.read_text()
    assert "<iframe" in body
    assert 'src="dashboard.html?ts=' in body
    assert "Awaiting analysis" not in body


def test_memo_section_when_file_exists(tmp_path: Path, all_series):
    (tmp_path / "executive_summary.md").write_text(
        "# Memo\n\nHeadline finding line.\n"
    )
    path = landing.render_landing(output_dir=tmp_path, series=all_series)
    body = path.read_text()
    assert "Client executive summary" in body
    assert "Headline finding line" in body


def test_memo_section_absent_when_file_missing(rendered: Path):
    body = rendered.read_text()
    assert "Client executive summary" not in body
