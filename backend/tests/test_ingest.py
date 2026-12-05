"""Tests for SOP cleaning, redaction, chunking, and internal-SOP guards."""

from __future__ import annotations

from pathlib import Path

import pdfplumber
import pytest

from app.sop_text import chunk_text, clean_text, redact
from scripts.ingest import select_sop_files


def test_redact_removes_email_phone_and_sensitive_lines() -> None:
    sample = (
        "Contact support at helpdesk@binaryworks.in for assistance.\n"
        "Reception number is +91 98765 43210 or 9123456789.\n"
        "Account No: 1234567890\n"
        "IFSC: HDFC0001234\n"
        "Guest Wi-Fi SSID: BW-Guest\n"
        "Passcode: secret123\n"
        "Keep this normal policy line with [ATZ] intact."
    )

    cleaned, count = redact(sample)

    assert "helpdesk@binaryworks.in" not in cleaned
    assert "[email removed]" in cleaned
    assert "98765 43210" not in cleaned
    assert "9123456789" not in cleaned
    assert cleaned.count("[phone removed]") == 2
    assert "Account No" not in cleaned
    assert "IFSC" not in cleaned
    assert "SSID" not in cleaned
    assert "Passcode" not in cleaned
    assert "[ATZ]" in cleaned
    assert count == 7


def test_chunk_text_respects_max_words_and_preserves_headings() -> None:
    long_para_one = " ".join(f"word{i}" for i in range(600))
    long_para_two = " ".join(f"term{i}" for i in range(320))
    sample = (
        "1.1 Booking Policy\n"
        f"{long_para_one}\n\n"
        "2.3 Cancellation Rules\n"
        f"{long_para_two}\n"
    )

    chunks = chunk_text(sample, target_words=350, max_words=450, overlap_words=50)

    assert len(chunks) >= 3
    for chunk in chunks:
        assert len(chunk["text"].split()) <= 450
    headings = {chunk["section_heading"] for chunk in chunks}
    assert "1.1 Booking Policy" in headings
    assert "2.3 Cancellation Rules" in headings


def test_clean_text_strips_doc_control_and_repeated_headers() -> None:
    page1 = (
        "BINARY WORKS\n"
        "Hot Desk SOP\n"
        "Document Control\n"
        "Process Owner Head of Community\n"
        "Reviewed By Ops Lead\n"
        "Controlled-Copy Notice: Printed copies are uncontrolled.\n"
        "1\n"
    )
    page2 = "BINARY WORKS\n1.1 Scope\nMembers may book desks online.\n2\n"
    page3 = "BINARY WORKS\n1.2 Check-in\nScan QR code at reception.\n3\n"

    cleaned = clean_text("\f".join([page1, page2, page3]))
    assert "BINARY WORKS" not in cleaned
    assert "Document Control" not in cleaned
    assert "Process Owner" not in cleaned
    assert "Controlled-Copy Notice" not in cleaned
    assert "Members may book desks online." in cleaned
    assert "Scan QR code at reception." in cleaned

    chunks = chunk_text(cleaned, target_words=5, max_words=20, overlap_words=0)
    assert [c["page_start"] for c in chunks] == [1, 2, 3]


def test_internal_guard_blocks_internal_sop_selection_and_opening(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sops_root = tmp_path / "knowledge" / "sops"
    customer_dir = sops_root / "customer"
    background_dir = sops_root / "background"
    internal_dir = sops_root / "internal"
    customer_dir.mkdir(parents=True)
    background_dir.mkdir(parents=True)
    internal_dir.mkdir(parents=True)

    (customer_dir / "SOP-001_Hot_Desking.pdf").write_bytes(b"%PDF-1.4")
    (internal_dir / "SOP-034_Billing_and_Invoicing.pdf").write_bytes(b"%PDF-1.4")

    csv_file = tmp_path / "sop_index.csv"
    csv_file.write_text(
        "file,sop_id,bw_doc_id,title,audience,department,version,last_updated,owner,original_file,notes\n"
        "SOP-001_Hot_Desking.pdf,SOP-001,DOC-1,Hot Desking,customer,Ops,1.0,2026-10-23,Lead,x,\n"
        "SOP-034_Billing_and_Invoicing.pdf,SOP-034,DOC-2,Billing,internal,Finance,1.0,2026-10-24,Lead,y,\n",
        encoding="utf-8",
    )

    real_open = pdfplumber.open

    def guarded_open(path, *args, **kwargs):
        normalized = str(path).replace("\\", "/").lower()
        if "sops/internal" in normalized:
            raise AssertionError(f"Attempted to open internal SOP: {path}")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(pdfplumber, "open", guarded_open)

    selected, warnings = select_sop_files(
        csv_path=csv_file,
        customer_dir=customer_dir,
        background_dir=background_dir,
    )

    assert len(selected) == 1
    assert selected[0].sop_id == "SOP-001"
    assert all("sops/internal" not in str(s.pdf_path).replace("\\", "/").lower() for s in selected)
    assert warnings == []
