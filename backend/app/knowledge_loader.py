"""Loaders for core knowledge, confirmed overrides, and brand metadata."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from app.config import (
    BRAND_FILE,
    CORE_KNOWLEDGE_FILE,
    OVERRIDES_FILE,
    ensure_not_internal_sop,
)

_HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
_SECTION_HEADING_RE = re.compile(r"^##\s+(?:\d+\.\s*)?(.+?)\s*$")
_ANSWER_LINE_RE = re.compile(r"^-\s*Confirmed answer:\s*(.*)$")
_BY_LINE_RE = re.compile(r"^-\s*Confirmed by:\s*(.*)$")
_DATE_LINE_RE = re.compile(r"^-\s*Date:\s*(.*)$")


def load_core(path: Path | None = None) -> str:
    """Return the full text of the core knowledge base markdown file."""
    target = ensure_not_internal_sop(path or CORE_KNOWLEDGE_FILE)
    return target.read_text(encoding="utf-8")


def load_overrides(path: Path | None = None) -> tuple[str, int]:
    """Parse confirmed overrides from overrides.md, ignoring HTML comments."""
    target = ensure_not_internal_sop(path or OVERRIDES_FILE)
    raw = target.read_text(encoding="utf-8")
    cleaned = _HTML_COMMENT_RE.sub("", raw)

    sections: list[tuple[str, str, str, str]] = []
    current_title: str | None = None
    answer = ""
    confirmed_by = ""
    date = ""

    def flush_current() -> None:
        if current_title is not None and answer:
            sections.append((current_title, answer, confirmed_by, date))

    for line in cleaned.splitlines():
        heading_match = _SECTION_HEADING_RE.match(line.strip())
        if heading_match:
            flush_current()
            current_title = heading_match.group(1).strip()
            answer = ""
            confirmed_by = ""
            date = ""
            continue

        if current_title is None:
            continue

        stripped = line.strip()
        if m := _ANSWER_LINE_RE.match(stripped):
            answer = m.group(1).strip()
        elif m := _BY_LINE_RE.match(stripped):
            confirmed_by = m.group(1).strip()
        elif m := _DATE_LINE_RE.match(stripped):
            date = m.group(1).strip()

    flush_current()

    if not sections:
        return ("No confirmed overrides yet.", 0)

    formatted: list[str] = []
    for title, ans, by, dt in sections:
        meta_parts = [p for p in (f"Confirmed by {by}" if by else "", dt) if p]
        meta = f" ({', '.join(meta_parts)})" if meta_parts else ""
        formatted.append(f"### {title}\n{ans}{meta}")

    return ("\n\n".join(formatted), len(formatted))


def load_brand(path: Path | None = None) -> dict[str, Any]:
    """Return the parsed brand configuration dictionary from brand.json."""
    target = ensure_not_internal_sop(path or BRAND_FILE)
    return json.loads(target.read_text(encoding="utf-8"))


class Knowledge:
    """In-memory container for core knowledge, overrides, and brand config."""

    def __init__(
        self,
        core_path: Path | None = None,
        overrides_path: Path | None = None,
        brand_path: Path | None = None,
    ) -> None:
        self._core_path = core_path
        self._overrides_path = overrides_path
        self._brand_path = brand_path
        self.core: str = ""
        self.overrides_text: str = ""
        self.overrides_count: int = 0
        self.brand: dict[str, Any] = {}
        self.reload()

    def reload(self) -> None:
        """Reload core knowledge, overrides, and brand config from disk."""
        self.core = load_core(self._core_path)
        self.overrides_text, self.overrides_count = load_overrides(
            self._overrides_path
        )
        self.brand = load_brand(self._brand_path)
