"""ChromaDB semantic retrieval and prompt formatting for allowed SOPs."""

from __future__ import annotations

import logging
import re
from collections import Counter
from typing import Any

import chromadb

from app.config import DATA_VECTORSTORE_DIR, settings
from app.embeddings import embed

logger = logging.getLogger(__name__)

COLLECTION_NAME = "bw_sops"
ALLOWED_AUDIENCES = ("customer", "background")

_DOC_ID_RE = re.compile(r"(?:BW-SOP-[A-Z0-9-]+|\bSOP-\d{3}(?:-\d+)?\b)")

_client: chromadb.ClientAPI | None = None
_collection: chromadb.Collection | None = None


def _get_collection() -> chromadb.Collection | None:
    """Lazily load the persistent Chroma collection, returning None if unavailable."""
    global _client, _collection
    if _collection is not None:
        return _collection

    if not DATA_VECTORSTORE_DIR.exists():
        logger.warning(
            "SOP vector store directory missing (%s). Run backend/scripts/ingest.py first.",
            DATA_VECTORSTORE_DIR,
        )
        return None

    try:
        if _client is None:
            _client = chromadb.PersistentClient(path=str(DATA_VECTORSTORE_DIR))
        collection = _client.get_collection(name=COLLECTION_NAME)
        if collection.count() == 0:
            logger.warning(
                "SOP collection '%s' is empty. Run backend/scripts/ingest.py first.",
                COLLECTION_NAME,
            )
            return None
        _collection = collection
        return _collection
    except Exception:
        logger.warning(
            "SOP collection '%s' is missing. Run backend/scripts/ingest.py first.",
            COLLECTION_NAME,
        )
        return None


def reset_collection_cache() -> None:
    """Clear the cached Chroma client/collection (primarily for tests)."""
    global _client, _collection
    _client = None
    _collection = None


def build_query(
    latest_user_message: str, previous_user_message: str | None = None
) -> str:
    """Combine previous and latest user messages so follow-ups keep context."""
    latest = (latest_user_message or "").strip()
    prev = (previous_user_message or "").strip() if previous_user_message else ""
    if prev and latest:
        return f"{prev} {latest}"
    return latest or prev


def retrieve(
    query: str,
    k: int = settings.SOP_CHUNKS_PER_QUESTION,
    max_distance: float | None = None,
) -> list[dict[str, Any]]:
    """Return up to k relevant customer/background SOP chunks within max_distance."""
    if not query or not query.strip() or k <= 0:
        return []

    collection = _get_collection()
    if collection is None:
        return []

    total_count = collection.count()
    if total_count == 0:
        logger.warning(
            "SOP collection '%s' is empty. Run backend/scripts/ingest.py first.",
            COLLECTION_NAME,
        )
        return []

    threshold = settings.MAX_DISTANCE if max_distance is None else max_distance
    query_embedding = embed([query.strip()])[0]
    n_results = min(k * 2, total_count)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where={"audience": {"$in": list(ALLOWED_AUDIENCES)}},
        include=["documents", "metadatas", "distances"],
    )

    documents = (results.get("documents") or [[]])[0]
    metadatas = (results.get("metadatas") or [[]])[0]
    distances = (results.get("distances") or [[]])[0]

    selected: list[dict[str, Any]] = []
    per_sop_counts: Counter[str] = Counter()

    for doc, meta, dist in zip(documents, metadatas, distances):
        if dist is None or dist > threshold:
            continue
        meta = meta or {}
        audience = str(meta.get("audience", "")).lower()
        if audience not in ALLOWED_AUDIENCES:
            continue

        sop_key = str(meta.get("sop_id") or meta.get("title") or "")
        if per_sop_counts[sop_key] >= 2:
            continue

        per_sop_counts[sop_key] += 1
        selected.append(
            {
                "text": doc or "",
                "distance": float(dist),
                "sop_id": str(meta.get("sop_id", "")),
                "title": str(meta.get("title", "")),
                "audience": audience,
                "department": str(meta.get("department", "")),
                "version": str(meta.get("version", "")),
                "last_updated": str(meta.get("last_updated", "")),
                "section_heading": str(meta.get("section_heading", "")),
                "page_start": int(meta.get("page_start", 1)),
                "chunk_index": int(meta.get("chunk_index", 0)),
            }
        )
        if len(selected) >= k:
            break

    return selected


def _sanitize_for_prompt(text: str) -> str:
    """Remove internal SOP/document ID codes before inserting text into prompt."""
    return _DOC_ID_RE.sub("[internal reference]", text)


def format_for_prompt(chunks: list[dict[str, Any]]) -> str:
    """Format retrieved SOP chunks as <sop> XML-style blocks without internal IDs."""
    if not chunks:
        return "No relevant SOP extract."

    blocks: list[str] = []
    for chunk in chunks:
        audience = _sanitize_for_prompt(str(chunk.get("audience", ""))).replace('"', "'")
        title = _sanitize_for_prompt(str(chunk.get("title", ""))).replace('"', "'")
        last_updated = _sanitize_for_prompt(
            str(chunk.get("last_updated", ""))
        ).replace('"', "'")
        section = _sanitize_for_prompt(
            str(chunk.get("section_heading", ""))
        ).replace('"', "'")
        body = _sanitize_for_prompt(str(chunk.get("text", "")).strip())

        blocks.append(
            f'<sop audience="{audience}" title="{title}" '
            f'last_updated="{last_updated}" section="{section}">\n'
            f"{body}\n"
            "</sop>"
        )

    return "\n\n".join(blocks)
