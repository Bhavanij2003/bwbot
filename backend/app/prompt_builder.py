"""Build static (prompt-cached) and per-turn prompt segments."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo

from app.config import SYSTEM_PROMPT_FILE, ensure_not_internal_sop, settings
from app.knowledge_loader import Knowledge

SPLIT_MARKER_PREFIX = "<!-- PER-TURN CONTEXT BELOW"
_FIRST_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_PLACEHOLDER_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
_ANY_PLACEHOLDER_RE = re.compile(r"\{\{.*?\}\}")


def _format_ist_datetime(now: datetime | None, timezone_name: str) -> str:
    """Format datetime as 'Friday, 4 December 2026, 9:42 PM IST'."""
    tz = ZoneInfo(timezone_name)
    if now is None:
        dt = datetime.now(tz)
    elif now.tzinfo is None:
        dt = now.replace(tzinfo=tz)
    else:
        dt = now.astimezone(tz)

    hour_12 = dt.hour % 12 or 12
    ampm = "AM" if dt.hour < 12 else "PM"
    return (
        f"{dt.strftime('%A')}, {dt.day} {dt.strftime('%B %Y')}, "
        f"{hour_12}:{dt.minute:02d} {ampm} IST"
    )


def _render_placeholders(template: str, mapping: dict[str, str], part_name: str) -> str:
    """Replace known {{PLACEHOLDER}} tokens in one pass and verify none remain."""

    def replace_match(match: re.Match[str]) -> str:
        key = match.group(1)
        if key in mapping:
            return mapping[key]
        return match.group(0)

    rendered = _PLACEHOLDER_RE.sub(replace_match, template)
    leftover = _ANY_PLACEHOLDER_RE.findall(rendered)
    if leftover:
        raise ValueError(
            f"Unreplaced placeholder(s) in {part_name} prompt: {', '.join(leftover)}"
        )
    return rendered


class PromptBuilder:
    """Splits system_prompt.md and renders static and per-turn prompt strings."""

    def __init__(
        self,
        knowledge: Knowledge | None = None,
        prompt_path: Path | None = None,
        timezone: str | None = None,
    ) -> None:
        self.knowledge = knowledge or Knowledge()
        self.prompt_path = ensure_not_internal_sop(prompt_path or SYSTEM_PROMPT_FILE)
        self.timezone = timezone or settings.TIMEZONE
        self._static_template, self._turn_template = self._load_templates()

    def _load_templates(self) -> tuple[str, str]:
        raw = self.prompt_path.read_text(encoding="utf-8")
        without_header = _FIRST_COMMENT_RE.sub("", raw, count=1).lstrip("\r\n")
        lines = without_header.splitlines()

        split_idx: int | None = None
        for idx, line in enumerate(lines):
            if line.lstrip().startswith(SPLIT_MARKER_PREFIX):
                split_idx = idx
                break

        if split_idx is None:
            raise ValueError(
                f"Missing required split marker '{SPLIT_MARKER_PREFIX}' in {self.prompt_path}"
            )

        static_part = "\n".join(lines[:split_idx]).strip()
        turn_part = "\n".join(lines[split_idx + 1 :]).strip()
        return static_part, turn_part

    def build_static(self) -> str:
        """Render the static prompt section with overrides and core knowledge."""
        return _render_placeholders(
            self._static_template,
            {
                "OVERRIDES": self.knowledge.overrides_text,
                "CORE_KNOWLEDGE": self.knowledge.core,
            },
            part_name="static",
        )

    def build_turn(
        self,
        channel: Literal["voice", "text"],
        sop_context: str | None = None,
        live_data: str | None = None,
        now: datetime | None = None,
    ) -> str:
        """Render the per-turn prompt section for a single user turn."""
        if channel not in ("voice", "text"):
            raise ValueError(f"channel must be 'voice' or 'text', got {channel!r}")

        sop_text = (
            sop_context
            if sop_context and sop_context.strip()
            else "No relevant SOP extract."
        )
        live_text = (
            live_data
            if live_data and live_data.strip()
            else "No live data available."
        )

        return _render_placeholders(
            self._turn_template,
            {
                "CURRENT_DATETIME_IST": _format_ist_datetime(now, self.timezone),
                "CHANNEL": channel,
                "SOP_CONTEXT": sop_text,
                "LIVE_DATA": live_text,
            },
            part_name="turn",
        )
