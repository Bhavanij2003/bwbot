"""Tests for config guards and knowledge loading."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.config import SOPS_INTERNAL_DIR, Settings, ensure_not_internal_sop
from app.knowledge_loader import Knowledge, load_brand, load_core, load_overrides


def test_overrides_excludes_empty_and_ignores_comments(tmp_path: Path) -> None:
    overrides_file = tmp_path / "overrides.md"
    overrides_file.write_text(
        """<!--
  ## 99. Commented Out Item
  - Confirmed answer: This should be ignored
  - Confirmed by: Nobody
  - Date: 2026-01-01
-->

# Confirmed answers

## 1. Public phone number
- Question for ops: Which number?
- Confirmed answer:
- Confirmed by:
- Date:

## 2. Opening hours
- Question for ops: What hours?
- Confirmed answer: Open Mon-Fri 8 AM to 9 PM IST.
- Confirmed by: Ops Lead
- Date: 2026-12-04

<!--
## 3. Another commented item
- Confirmed answer: Ignore me too
- Confirmed by: Someone
- Date: 2026-12-04
-->

## 4. Deposit
- Question for ops: How much?
- Confirmed answer:   
- Confirmed by: Finance
- Date: 2026-12-04
""",
        encoding="utf-8",
    )

    text, count = load_overrides(overrides_file)
    assert count == 1
    assert "### Opening hours" in text
    assert "Open Mon-Fri 8 AM to 9 PM IST. (Confirmed by Ops Lead, 2026-12-04)" in text
    assert "Public phone number" not in text
    assert "Deposit" not in text
    assert "Commented Out Item" not in text
    assert "Another commented item" not in text


def test_overrides_when_all_empty_returns_default(tmp_path: Path) -> None:
    overrides_file = tmp_path / "overrides.md"
    overrides_file.write_text(
        """## 1. Item One
- Confirmed answer:
- Confirmed by:
- Date:
""",
        encoding="utf-8",
    )

    text, count = load_overrides(overrides_file)
    assert text == "No confirmed overrides yet."
    assert count == 0


def test_knowledge_reload_updates_values(tmp_path: Path) -> None:
    core_file = tmp_path / "core.md"
    overrides_file = tmp_path / "overrides.md"
    brand_file = tmp_path / "brand.json"

    core_file.write_text("Initial core", encoding="utf-8")
    overrides_file.write_text("## 1. Rule\n- Confirmed answer:\n", encoding="utf-8")
    brand_file.write_text(json.dumps({"assistant_name": "BW"}), encoding="utf-8")

    knowledge = Knowledge(
        core_path=core_file,
        overrides_path=overrides_file,
        brand_path=brand_file,
    )
    assert knowledge.core == "Initial core"
    assert knowledge.overrides_count == 0
    assert knowledge.brand["assistant_name"] == "BW"

    core_file.write_text("Updated core", encoding="utf-8")
    overrides_file.write_text(
        "## 1. Rule\n- Confirmed answer: Yes.\n- Confirmed by: Ops\n- Date: 2026-12-04\n",
        encoding="utf-8",
    )
    knowledge.reload()

    assert knowledge.core == "Updated core"
    assert knowledge.overrides_count == 1
    assert "### Rule" in knowledge.overrides_text


def test_real_knowledge_files_load() -> None:
    core = load_core()
    assert len(core) > 1000
    brand = load_brand()
    assert brand["company_name"] == "Binary Works"


def test_internal_sop_access_is_blocked() -> None:
    forbidden = SOPS_INTERNAL_DIR / "SOP-034_Billing_and_Invoicing.pdf"
    with pytest.raises(PermissionError):
        ensure_not_internal_sop(forbidden)
    with pytest.raises(PermissionError):
        load_core(forbidden)


def test_missing_api_key_raises_expected_message(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    empty_env = tmp_path / ".env"
    empty_env.write_text("CLAUDE_MODEL=test-model\n", encoding="utf-8")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("CLAUDE_MODEL", raising=False)

    with pytest.raises(ValueError, match="ANTHROPIC_API_KEY missing in .env"):
        Settings(_env_file=empty_env)
