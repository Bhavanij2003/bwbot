"""SOP text cleaning, PII/secret redaction, and section-aware chunking."""

from __future__ import annotations

import re
from collections import Counter

_DOC_CONTROL_PREFIXES = (
    "process owner",
    "business owner",
    "prepared by",
    "reviewed by",
    "approved by",
    "classification",
    "department category",
    "review cycle",
)

_CONTROLLED_NOTICE_RE = re.compile(
    r"^controlled[- ]copy\s+(?:notice|note)\b", re.IGNORECASE
)
_PAGE_X_OF_Y_RE = re.compile(r"^page\s+\d+(?:\s+of\s+\d+)?$", re.IGNORECASE)
_STANDALONE_PAGE_NUM_RE = re.compile(r"^\d{1,3}$")
_BINARY_WORKS_RE = re.compile(r"^binary\s+works$", re.IGNORECASE)

_SECTION_HEADING_RE = re.compile(
    r"^(?:[1-9]\d?(?:\.\d+)*)\s+[A-Z][^\n]{1,120}$"
)

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_INDIAN_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"
)
_SENSITIVE_LINE_RE = re.compile(
    r"\b(?:account\s+no\b\.?|ifsc\b|passcode\b|password\b|ssid\b|gstin\b|upi\s+id\b)",
    re.IGNORECASE,
)


def _collapse_spaces(line: str) -> str:
    return re.sub(r"[ \t]+", " ", line).strip()


def _is_doc_control_line(stripped: str) -> bool:
    lower = stripped.lower()
    if lower == "document control":
        return True
    return any(
        lower == prefix or lower.startswith(prefix + " ") or lower.startswith(prefix + ":")
        for prefix in _DOC_CONTROL_PREFIXES
    )


def _find_repeated_lines(pages: list[str]) -> set[str]:
    """Identify header/footer lines appearing on most pages."""
    if len(pages) < 3:
        return set()
    page_counts: Counter[str] = Counter()
    for page in pages:
        unique_lines = {
            _collapse_spaces(line)
            for line in page.replace("\r\n", "\n").split("\n")
            if _collapse_spaces(line)
        }
        for line in unique_lines:
            page_counts[line] += 1
    threshold = max(2, (len(pages) // 2) + 1)
    return {
        line
        for line, count in page_counts.items()
        if count >= threshold and len(line) <= 120
    }


def clean_text(text: str) -> str:
    """Normalize whitespace and strip headers, footers, and Document Control blocks."""
    has_form_feed = "\f" in text
    pages = text.split("\f") if has_form_feed else [text]
    repeated_lines = _find_repeated_lines(pages)

    cleaned_pages: list[str] = []
    for page in pages:
        raw_lines = page.replace("\r\n", "\n").split("\n")
        out_lines: list[str] = []
        in_doc_control = False
        in_controlled_notice = False

        # Detect trailing standalone page number on multi-page PDFs
        last_non_empty_idx: int | None = None
        if has_form_feed:
            for i in range(len(raw_lines) - 1, -1, -1):
                if raw_lines[i].strip():
                    last_non_empty_idx = i
                    break

        for idx, raw_line in enumerate(raw_lines):
            line = _collapse_spaces(raw_line)

            if not line:
                in_controlled_notice = False
                if out_lines and out_lines[-1] != "":
                    out_lines.append("")
                continue

            if idx == last_non_empty_idx and _STANDALONE_PAGE_NUM_RE.match(line):
                in_doc_control = False
                in_controlled_notice = False
                continue

            if line in repeated_lines:
                continue
            if _BINARY_WORKS_RE.match(line) or _PAGE_X_OF_Y_RE.match(line):
                continue

            if _CONTROLLED_NOTICE_RE.match(line):
                in_controlled_notice = True
                in_doc_control = False
                continue

            if in_controlled_notice:
                if _SECTION_HEADING_RE.match(line):
                    in_controlled_notice = False
                else:
                    continue

            if _is_doc_control_line(line):
                in_doc_control = True
                continue

            if in_doc_control:
                if _SECTION_HEADING_RE.match(line) or line.startswith(("•", "-", "*")):
                    in_doc_control = False
                elif line.lower().startswith("supersedes"):
                    continue
                elif len(line.split()) <= 6 and ":" not in line:
                    # Wrapped continuation of Document Control field (e.g. "Controller")
                    continue
                else:
                    in_doc_control = False

            out_lines.append(line)

        page_text = "\n".join(out_lines).strip()
        page_text = re.sub(r"\n{3,}", "\n\n", page_text)
        cleaned_pages.append(page_text)

    if has_form_feed:
        joined = "\n\f\n".join(cleaned_pages).strip(" \t\r\n")
    else:
        joined = cleaned_pages[0] if cleaned_pages else ""
    return re.sub(r"\n{3,}", "\n\n", joined).strip(" \t\r\n")


def redact(text: str) -> tuple[str, int]:
    """Redact emails, Indian phone numbers, and lines with sensitive credential labels."""
    redactions = 0
    kept_lines: list[str] = []

    for line in text.replace("\r\n", "\n").split("\n"):
        if _SENSITIVE_LINE_RE.search(line):
            redactions += 1
            continue

        line, email_count = _EMAIL_RE.subn("[email removed]", line)
        line, phone_count = _INDIAN_PHONE_RE.subn("[phone removed]", line)
        redactions += email_count + phone_count
        kept_lines.append(line)

    result = "\n".join(kept_lines)
    result = re.sub(r"\n{3,}", "\n\n", result).strip(" \t\r\n")
    return result, redactions


def _word_count(text: str) -> int:
    return len(text.split())


def _split_oversized_block(
    block: str, max_words: int, overlap_words: int
) -> list[str]:
    words = block.split()
    if len(words) <= max_words:
        return [block]
    step = max(1, max_words - min(overlap_words, max_words - 1))
    slices: list[str] = []
    start = 0
    while start < len(words):
        end = min(len(words), start + max_words)
        slices.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start += step
    return slices


def _tail_overlap_words(text: str, overlap_words: int) -> str:
    if overlap_words <= 0:
        return ""
    words = text.split()
    if not words:
        return ""
    return " ".join(words[-overlap_words:])


def _parse_sections(text: str) -> list[tuple[str, list[tuple[str, int]], int]]:
    """Split text into (section_heading, [(line, page_num), ...], page_start) tuples."""
    sections: list[tuple[str, list[tuple[str, int]], int]] = []
    current_heading = "Overview"
    current_lines: list[tuple[str, int]] = []
    current_page = 1
    section_page_start = 1

    for raw_line in text.replace("\r\n", "\n").split("\n"):
        if "\f" in raw_line:
            parts = raw_line.split("\f")
            for idx, part in enumerate(parts):
                if idx > 0:
                    current_page += 1
                piece = part.strip()
                if not piece:
                    continue
                if _SECTION_HEADING_RE.match(piece):
                    if any(ln for ln, _ in current_lines):
                        sections.append(
                            (current_heading, current_lines, section_page_start)
                        )
                    current_heading = piece
                    current_lines = [(piece, current_page)]
                    section_page_start = current_page
                else:
                    if not current_lines:
                        section_page_start = current_page
                    current_lines.append((piece, current_page))
            continue

        line = raw_line.strip()
        if _SECTION_HEADING_RE.match(line):
            if any(ln for ln, _ in current_lines):
                sections.append(
                    (current_heading, current_lines, section_page_start)
                )
            current_heading = line
            current_lines = [(line, current_page)]
            section_page_start = current_page
        else:
            if not current_lines and line:
                section_page_start = current_page
            if line or (current_lines and current_lines[-1][0] != ""):
                current_lines.append((line, current_page))

    if any(ln for ln, _ in current_lines):
        sections.append((current_heading, current_lines, section_page_start))

    return sections


def _lines_to_units(
    lines: list[tuple[str, int]], max_words: int, overlap_words: int
) -> list[tuple[str, int]]:
    """Convert (line, page) entries into word-bounded (unit_text, page_start) blocks."""
    units: list[tuple[str, int]] = []
    for line, page in lines:
        if not line:
            continue
        if _word_count(line) <= max_words:
            units.append((line, page))
        else:
            for piece in _split_oversized_block(line, max_words, overlap_words):
                units.append((piece, page))
    return units


def chunk_text(
    text: str,
    target_words: int = 350,
    max_words: int = 450,
    overlap_words: int = 50,
) -> list[dict]:
    """Split text on section headings and pack into overlapping chunks <= max_words."""
    if not text or not text.strip():
        return []

    sections = _parse_sections(text)
    if not sections:
        return []

    # Merge consecutive small sections if combined size stays within target_words
    merged_sections: list[tuple[str, list[tuple[str, int]], int]] = []
    for heading, line_entries, page_start in sections:
        if not merged_sections:
            merged_sections.append((heading, list(line_entries), page_start))
            continue

        prev_heading, prev_lines, prev_page = merged_sections[-1]
        prev_words = sum(_word_count(ln) for ln, _ in prev_lines if ln)
        cur_words = sum(_word_count(ln) for ln, _ in line_entries if ln)
        if prev_words < 250 and (prev_words + cur_words) <= target_words:
            combined_heading = (
                heading if prev_heading == "Overview" else prev_heading
            )
            merged_sections[-1] = (
                combined_heading,
                prev_lines + [("", prev_page)] + list(line_entries),
                prev_page,
            )
        else:
            merged_sections.append((heading, list(line_entries), page_start))

    chunks: list[dict] = []
    for heading, line_entries, page_start in merged_sections:
        full_body = re.sub(
            r"\n{3,}", "\n\n", "\n".join(ln for ln, _ in line_entries).strip()
        )
        if not full_body:
            continue

        if _word_count(full_body) <= max_words:
            chunks.append(
                {
                    "text": full_body,
                    "section_heading": heading,
                    "page_start": page_start,
                }
            )
            continue

        units = _lines_to_units(line_entries, max_words, overlap_words)
        current_text = ""
        current_page = page_start

        for unit_text, unit_page in units:
            unit_words = _word_count(unit_text)
            if not current_text:
                current_text = unit_text
                current_page = unit_page
                continue

            candidate = f"{current_text}\n{unit_text}"
            candidate_words = _word_count(candidate)
            if candidate_words <= target_words or (
                _word_count(current_text) < 250 and candidate_words <= max_words
            ):
                current_text = candidate
            else:
                chunks.append(
                    {
                        "text": current_text,
                        "section_heading": heading,
                        "page_start": current_page,
                    }
                )
                overlap = _tail_overlap_words(current_text, overlap_words)
                if overlap and (len(overlap.split()) + unit_words) <= max_words:
                    current_text = f"{overlap}\n{unit_text}"
                else:
                    current_text = unit_text
                current_page = unit_page

        if current_text:
            chunks.append(
                {
                    "text": current_text,
                    "section_heading": heading,
                    "page_start": current_page,
                }
            )

    return chunks
