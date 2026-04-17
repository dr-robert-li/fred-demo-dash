"""Tests for the dashboard renderer and the Flask status app."""

from __future__ import annotations

from pathlib import Path

import pytest

from fred_dash import dashboard, status_app


def test_dashboard_writes_html(tmp_path: Path, all_series):
    out = tmp_path / "dashboard.html"
    dashboard.build_dashboard(
        cpi=all_series["CPIAUCSL"],
        unrate=all_series["UNRATE"],
        fedfunds=all_series["FEDFUNDS"],
        output_path=out,
    )
    assert out.exists()
    body = out.read_text()
    assert "Phillips Curve" in body
    assert "FRED" in body


@pytest.fixture()
def client():
    app = status_app.create_app()
    app.testing = True
    return app.test_client()


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.get_json()
    assert body["status"] == "ok"
    assert "version" in body


def test_index_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"FRED Dash" in response.data


def test_series_preview_allow_list(client):
    response = client.get("/series/FEDFUNDS?limit=3")
    assert response.status_code == 200
    body = response.get_json()
    assert body["series_id"] == "FEDFUNDS"
    assert body["count"] == 3
    assert len(body["observations"]) == 3


def test_series_preview_rejects_unknown(client):
    response = client.get("/series/NOT_A_SERIES")
    assert response.status_code == 400
