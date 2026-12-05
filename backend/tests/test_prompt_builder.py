"""Tests for PromptBuilder static and per-turn prompt rendering."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from app.knowledge_loader import Knowledge
from app.prompt_builder import PromptBuilder

SAMPLE_PROMPT = """<!--
  HEADER COMMENT THAT MUST BE REMOVED
-->

You are BW Assistant.

<confirmed_overrides>
{{OVERRIDES}}
</confirmed_overrides>

<core_knowledge>
{{CORE_KNOWLEDGE}}
</core_knowledge>

<!-- PER-TURN CONTEXT BELOW (do not edit this line) -->

Current date and time: {{CURRENT_DATETIME_IST}}
Channel: {{CHANNEL}}

<sop_context>
{{SOP_CONTEXT}}
</sop_context>

<live_data>
{{LIVE_DATA}}
</live_data>
"""


def _make_knowledge(tmp_path: Path) -> Knowledge:
    core_file = tmp_path / "core.md"
    overrides_file = tmp_path / "overrides.md"
    brand_file = tmp_path / "brand.json"

    core_file.write_text("Binary Works core facts.", encoding="utf-8")
    overrides_file.write_text(
        "## 1. Hours\n- Confirmed answer: 8am to 9pm.\n- Confirmed by: Ops\n- Date: 2026-12-04\n",
        encoding="utf-8",
    )
    brand_file.write_text(json.dumps({"assistant_name": "BW"}), encoding="utf-8")

    return Knowledge(
        core_path=core_file,
        overrides_path=overrides_file,
        brand_path=brand_file,
    )


def test_static_and_turn_render_cleanly_and_static_is_identical(tmp_path: Path) -> None:
    prompt_file = tmp_path / "system_prompt.md"
    prompt_file.write_text(SAMPLE_PROMPT, encoding="utf-8")
    knowledge = _make_knowledge(tmp_path)

    builder = PromptBuilder(knowledge=knowledge, prompt_path=prompt_file)

    static_first = builder.build_static()
    static_second = builder.build_static()
    assert static_first == static_second
    assert "{{" not in static_first
    assert "HEADER COMMENT" not in static_first
    assert "PER-TURN CONTEXT BELOW" not in static_first
    assert "Binary Works core facts." in static_first
    assert "8am to 9pm." in static_first

    dt = datetime(2026, 12, 4, 21, 42, tzinfo=ZoneInfo("Asia/Kolkata"))
    turn = builder.build_turn(
        channel="voice",
        sop_context="Meeting room extract.",
        live_data="No events today.",
        now=dt,
    )
    assert "{{" not in turn
    assert "PER-TURN CONTEXT BELOW" not in turn
    assert "Channel: voice" in turn
    assert "Friday, 4 December 2026, 9:42 PM IST" in turn
    assert "Meeting room extract." in turn
    assert "No events today." in turn


def test_turn_defaults_when_sop_and_live_empty(tmp_path: Path) -> None:
    prompt_file = tmp_path / "system_prompt.md"
    prompt_file.write_text(SAMPLE_PROMPT, encoding="utf-8")
    builder = PromptBuilder(knowledge=_make_knowledge(tmp_path), prompt_path=prompt_file)

    turn = builder.build_turn(channel="text", sop_context="", live_data=None)
    assert "{{" not in turn
    assert "Channel: text" in turn
    assert "No relevant SOP extract." in turn
    assert "No live data available." in turn


def test_missing_split_marker_raises(tmp_path: Path) -> None:
    prompt_file = tmp_path / "system_prompt.md"
    prompt_file.write_text(
        "<!-- header -->\nYou are BW Assistant.\n{{CORE_KNOWLEDGE}}\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="PER-TURN CONTEXT BELOW"):
        PromptBuilder(knowledge=_make_knowledge(tmp_path), prompt_path=prompt_file)


def test_leftover_placeholder_raises(tmp_path: Path) -> None:
    prompt_file = tmp_path / "system_prompt.md"
    prompt_file.write_text(
        SAMPLE_PROMPT.replace("{{CORE_KNOWLEDGE}}", "{{CORE_KNOWLEDGE}}\n{{UNKNOWN_VAR}}"),
        encoding="utf-8",
    )
    builder = PromptBuilder(knowledge=_make_knowledge(tmp_path), prompt_path=prompt_file)

    with pytest.raises(ValueError, match="UNKNOWN_VAR"):
        builder.build_static()
