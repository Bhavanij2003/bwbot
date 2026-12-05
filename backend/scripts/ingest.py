"""Ingest allowed SOP PDFs (customer & background) into chunks and ChromaDB."""

from __future__ import annotations

import csv
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import chromadb
import pdfplumber

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import (  # noqa: E402
    DATA_CHUNKS_DIR,
    DATA_EXTRACTED_DIR,
    DATA_VECTORSTORE_DIR,
    SOP_INDEX_FILE,
    SOPS_BACKGROUND_DIR,
    SOPS_CUSTOMER_DIR,
    ensure_not_internal_sop,
)
from app.embeddings import embed  # noqa: E402
from app.sop_text import chunk_text, clean_text, redact  # noqa: E402

ALLOWED_AUDIENCES = ("customer", "background")
COLLECTION_NAME = "bw_sops"


@dataclass
class SelectedSop:
    """Metadata and resolved safe file path for an allowed SOP."""

    sop_id: str
    title: str
    audience: str
    department: str
    version: str
    last_updated: str
    file_name: str
    pdf_path: Path


@dataclass
class SopSummaryRow:
    """Per-SOP ingestion summary for the CLI report."""

    sop_id: str
    title: str
    audience: str
    pages: int
    chunks: int
    redactions: int
    possibly_scanned_pages: int = 0
    warnings: list[str] = field(default_factory=list)


def _assert_safe_sop_path(path: Path) -> Path:
    """Reject any path targeting sops/internal."""
    normalized = str(path).replace("\\", "/").lower()
    if "sops/internal" in normalized:
        raise PermissionError(f"Refusing internal SOP path: {path}")
    return ensure_not_internal_sop(path)


def select_sop_files(
    csv_path: Path = SOP_INDEX_FILE,
    customer_dir: Path = SOPS_CUSTOMER_DIR,
    background_dir: Path = SOPS_BACKGROUND_DIR,
) -> tuple[list[SelectedSop], list[str]]:
    """Select allowed customer/background SOPs from sop_index.csv and collect warnings."""
    warnings: list[str] = []
    selected: list[SelectedSop] = []

    allowed_dirs = {
        "customer": customer_dir,
        "background": background_dir,
    }

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    csv_by_file: dict[str, str] = {}
    for row in rows:
        file_name = (row.get("file") or "").strip()
        audience = (row.get("audience") or "").strip().lower()
        if file_name:
            csv_by_file[file_name] = audience

        if audience not in ALLOWED_AUDIENCES:
            continue

        sop_id = (row.get("sop_id") or "").strip()
        target_dir = allowed_dirs[audience]
        candidate = target_dir / file_name
        _assert_safe_sop_path(candidate)

        if not candidate.exists():
            other_audience = "background" if audience == "customer" else "customer"
            other_path = allowed_dirs[other_audience] / file_name
            if other_path.exists():
                warnings.append(
                    f"{sop_id}: CSV audience '{audience}' does not match folder "
                    f"(found in '{other_audience}/'); skipping."
                )
            else:
                warnings.append(
                    f"{sop_id}: missing file '{audience}/{file_name}'; skipping."
                )
            continue

        selected.append(
            SelectedSop(
                sop_id=sop_id,
                title=(row.get("title") or "").strip(),
                audience=audience,
                department=(row.get("department") or "").strip(),
                version=(row.get("version") or "").strip(),
                last_updated=(row.get("last_updated") or "").strip(),
                file_name=file_name,
                pdf_path=candidate,
            )
        )

    # Check only customer/ and background/ folders (never internal/) for unlisted or mismatched PDFs
    for folder_audience, folder_path in allowed_dirs.items():
        if not folder_path.exists():
            continue
        for pdf_file in sorted(folder_path.glob("*.pdf")):
            if pdf_file.name not in csv_by_file:
                warnings.append(
                    f"Unlisted PDF in {folder_audience}/: {pdf_file.name} (missing from CSV)."
                )
            elif csv_by_file[pdf_file.name] != folder_audience:
                warnings.append(
                    f"Folder mismatch for {pdf_file.name}: in '{folder_audience}/' "
                    f"but CSV audience is '{csv_by_file[pdf_file.name]}'."
                )

    return selected, warnings


def _extract_pdf_pages(pdf_path: Path) -> tuple[list[str], int]:
    """Extract text page by page and count pages with fewer than 20 words."""
    _assert_safe_sop_path(pdf_path)
    pages_text: list[str] = []
    possibly_scanned = 0
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            if len(text.split()) < 20:
                possibly_scanned += 1
            pages_text.append(text)
    return pages_text, possibly_scanned


def _store_in_chroma(
    chunks: list[dict],
    vectorstore_dir: Path = DATA_VECTORSTORE_DIR,
    collection_name: str = COLLECTION_NAME,
    batch_size: int = 64,
) -> None:
    """Recreate the persistent ChromaDB collection and insert embedded chunks."""
    vectorstore_dir.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(vectorstore_dir))

    try:
        client.delete_collection(name=collection_name)
    except Exception:
        pass

    collection = client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        texts = [item["text"] for item in batch]
        vectors = embed(texts)
        collection.add(
            ids=[item["id"] for item in batch],
            embeddings=vectors,
            documents=texts,
            metadatas=[item["metadata"] for item in batch],
        )


def ingest(
    csv_path: Path = SOP_INDEX_FILE,
    customer_dir: Path = SOPS_CUSTOMER_DIR,
    background_dir: Path = SOPS_BACKGROUND_DIR,
    extracted_dir: Path = DATA_EXTRACTED_DIR,
    chunks_dir: Path = DATA_CHUNKS_DIR,
    vectorstore_dir: Path = DATA_VECTORSTORE_DIR,
) -> tuple[list[SopSummaryRow], list[str], list[dict]]:
    """Run full SOP extraction, redaction, chunking, and vector indexing."""
    selected, global_warnings = select_sop_files(
        csv_path=csv_path,
        customer_dir=customer_dir,
        background_dir=background_dir,
    )

    extracted_dir.mkdir(parents=True, exist_ok=True)
    chunks_dir.mkdir(parents=True, exist_ok=True)

    summaries: list[SopSummaryRow] = []
    all_chunks: list[dict] = []

    for sop in selected:
        pages_text, possibly_scanned = _extract_pdf_pages(sop.pdf_path)
        joined = "\f".join(pages_text)
        cleaned = clean_text(joined)
        redacted, redactions = redact(cleaned)

        extracted_text = re.sub(r"\n{3,}", "\n\n", redacted.replace("\f", "")).strip()
        (extracted_dir / f"{sop.sop_id}.txt").write_text(
            extracted_text + "\n", encoding="utf-8"
        )

        sop_chunks = chunk_text(redacted)
        row_warnings: list[str] = []
        if possibly_scanned > 0:
            row_warnings.append(f"{possibly_scanned} possibly scanned page(s)")
        if not sop_chunks:
            row_warnings.append("0 chunks produced")

        for idx, chunk in enumerate(sop_chunks):
            chunk_id = f"{sop.sop_id}-{idx}"
            metadata = {
                "sop_id": sop.sop_id,
                "title": sop.title,
                "audience": sop.audience,
                "department": sop.department,
                "version": sop.version,
                "last_updated": sop.last_updated,
                "section_heading": chunk["section_heading"],
                "page_start": int(chunk["page_start"]),
                "chunk_index": idx,
            }
            all_chunks.append(
                {
                    "id": chunk_id,
                    "text": chunk["text"],
                    "metadata": metadata,
                }
            )

        summaries.append(
            SopSummaryRow(
                sop_id=sop.sop_id,
                title=sop.title,
                audience=sop.audience,
                pages=len(pages_text),
                chunks=len(sop_chunks),
                redactions=redactions,
                possibly_scanned_pages=possibly_scanned,
                warnings=row_warnings,
            )
        )

    chunks_jsonl_path = chunks_dir / "chunks.jsonl"
    with chunks_jsonl_path.open("w", encoding="utf-8") as handle:
        for item in all_chunks:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")

    if all_chunks:
        _store_in_chroma(all_chunks, vectorstore_dir=vectorstore_dir)

    return summaries, global_warnings, all_chunks


def _print_report(summaries: list[SopSummaryRow], global_warnings: list[str]) -> None:
    header = (
        f"{'SOP ID':<9} | {'Title':<30} | {'Audience':<10} | "
        f"{'Pages':>5} | {'Chunks':>6} | {'Redact':>6} | Warnings"
    )
    print(header)
    print("-" * len(header))
    for row in summaries:
        warn_text = "; ".join(row.warnings) if row.warnings else "-"
        print(
            f"{row.sop_id:<9} | {row.title[:30]:<30} | {row.audience:<10} | "
            f"{row.pages:>5} | {row.chunks:>6} | {row.redactions:>6} | {warn_text}"
        )

    total_files = len(summaries)
    total_pages = sum(r.pages for r in summaries)
    total_chunks = sum(r.chunks for r in summaries)
    total_redactions = sum(r.redactions for r in summaries)
    total_scanned = sum(r.possibly_scanned_pages for r in summaries)
    total_warnings = len(global_warnings) + sum(len(r.warnings) for r in summaries)

    print("\nTotals:")
    print(f"  Files indexed:          {total_files}")
    print(f"  Total pages:            {total_pages}")
    print(f"  Possibly scanned pages: {total_scanned}")
    print(f"  Total chunks:           {total_chunks}")
    print(f"  Total redactions:       {total_redactions}")
    print(f"  Total warnings:         {total_warnings}")

    if global_warnings:
        print("\nGlobal warnings:")
        for w in global_warnings:
            print(f"  - {w}")


if __name__ == "__main__":
    summary_rows, warnings, _ = ingest()
    _print_report(summary_rows, warnings)
