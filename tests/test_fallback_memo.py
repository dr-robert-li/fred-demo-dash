"""Tests that lock the fallback executive summary memo fixture.

The fallback is copied into ``output/executive_summary.md`` by the
Phase 3 offramp in ``ant-demo-run`` if the scoped ``fred-analyst``
agent fails or times out. A regression in the fixture would silently
degrade the demo, so we lock its shape here.
"""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def memo_text(repo_root: Path) -> str:
    path = repo_root / "fixtures" / "executive_summary_fallback.md"
    assert path.exists(), f"Fallback memo is missing at {path}"
    return path.read_text(encoding="utf-8")


def test_memo_is_non_trivial(memo_text: str):
    assert len(memo_text) > 1200, "Fallback memo shrank suspiciously"


def test_memo_cites_every_required_series(memo_text: str):
    for series_id in ("FEDFUNDS", "CPIAUCSL", "UNRATE"):
        assert series_id in memo_text, f"Fallback memo missing {series_id} citation"


def test_memo_mentions_phillips(memo_text: str):
    assert "Phillips" in memo_text


def test_memo_has_portfolio_implications(memo_text: str):
    lowered = memo_text.lower()
    assert "portfolio" in lowered
    assert "implications" in lowered


def test_memo_answers_reference_motivation(memo_text: str):
    # The exact Anthropic reference motivation must be preserved so a
    # reader can match the memo to the client scenario that prompted it.
    needle = "Federal Reserve policy changes might impact portfolio"
    assert needle in memo_text
