"""Tests for SOP semantic retrieval and prompt formatting."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest

from app import retriever
from app.retriever import (
    _get_collection,
    build_query,
    format_for_prompt,
    reset_collection_cache,
    retrieve,
)


def _require_populated_index() -> None:
    collection = _get_collection()
    if collection is None or collection.count() == 0:
        pytest.skip("SOP vector store is empty; run backend/scripts/ingest.py first.")


def test_format_for_prompt_empty_returns_exact_message() -> None:
    assert format_for_prompt([]) == "No relevant SOP extract."


def test_format_for_prompt_strips_internal_sop_ids() -> None:
    fake_chunks = [
        {
            "audience": "customer",
            "title": "Hot Desking",
            "last_updated": "2026-10-23",
            "section_heading": "1.1 Scope",
            "sop_id": "SOP-001",
            "distance": 0.25,
            "text": "Doc ID: BW-SOP-HDS-001 | Cross-ref SOP-002 and BW-SOP-OPS-034.",
        }
    ]
    formatted = format_for_prompt(fake_chunks)
    assert "BW-SOP" not in formatted
    assert "SOP-0" not in formatted
    assert "0.25" not in formatted
    assert '<sop audience="customer" title="Hot Desking"' in formatted


def test_build_query_combines_previous_and_latest() -> None:
    assert build_query("and for students?", "What are the hours?") == (
        "What are the hours? and for students?"
    )
    assert build_query("Day pass price", None) == "Day pass price"


def test_retrieve_real_index_enforces_audience_cap_and_formatting() -> None:
    _require_populated_index()

    results = retrieve("how do I book or cancel a meeting room", k=4)
    assert len(results) > 0
    assert len(results) <= 4

    sop_counts = Counter(item["sop_id"] for item in results)
    assert all(count <= 2 for count in sop_counts.values())
    assert all(item["audience"] in ("customer", "background") for item in results)

    formatted = format_for_prompt(results)
    assert "BW-SOP" not in formatted
    assert "SOP-0" not in formatted


def test_missing_collection_logs_warning_and_returns_empty(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    reset_collection_cache()
    monkeypatch.setattr(retriever, "DATA_VECTORSTORE_DIR", tmp_path / "missing_vs")

    with caplog.at_level("WARNING"):
        results = retrieve("hot desk", k=4)

    assert results == []
    assert "Run backend/scripts/ingest.py first" in caplog.text
    reset_collection_cache()
