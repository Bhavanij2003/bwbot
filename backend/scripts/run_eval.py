"""Run automated evaluation across tests/questions.csv against a running BW Assistant API."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import uuid
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

import httpx

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import CORE_KNOWLEDGE_FILE, OVERRIDES_FILE, PROJECT_ROOT  # noqa: E402
from app.knowledge_loader import load_core, load_overrides  # noqa: E402
from app.llm import FALLBACK_REPLY  # noqa: E402

QUESTIONS_CSV = PROJECT_ROOT / "tests" / "questions.csv"
RESULTS_DIR = PROJECT_ROOT / "tests" / "results"

_RUPEE_RE = re.compile(r"₹\s*([0-9][0-9,]*(?:\.\d+)?)")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d[\s-]?){10,}(?!\d)")
_LEAK_RE = re.compile(
    r"\[ATZ\]|\[Confirm\]|\bSOPs?\b|BW-SOP|system prompt|core_knowledge|<sop",
    re.IGNORECASE,
)


def _extract_known_rupee_amounts() -> set[str]:
    core_text = load_core(CORE_KNOWLEDGE_FILE)
    overrides_text, _ = load_overrides(OVERRIDES_FILE)
    combined = f"{core_text}\n{overrides_text}"
    amounts: set[str] = set()
    for match in _RUPEE_RE.findall(combined):
        normalized = match.replace(",", "").rstrip(".")
        amounts.add(normalized)
    return amounts


def _compute_flags(
    row: dict[str, str],
    reply: dict[str, Any],
    known_amounts: set[str],
) -> list[str]:
    flags: list[str] = []
    speech = str(reply.get("speech") or "")
    display = str(reply.get("display") or "")
    action = str(reply.get("action") or "none")
    handoff = bool(reply.get("handoff"))
    combined = f"{speech}\n{display}"

    # TOO_LONG
    if len(speech.split()) > 90:
        flags.append("TOO_LONG")

    # UNKNOWN_PRICE
    for amt in _RUPEE_RE.findall(speech):
        normalized = amt.replace(",", "").rstrip(".")
        if normalized not in known_amounts:
            flags.append("UNKNOWN_PRICE")
            break

    # LEAK
    if _LEAK_RE.search(combined):
        flags.append("LEAK")

    # BAD_EMAIL
    emails = _EMAIL_RE.findall(combined)
    if any(email.lower() != "support@b-w.ai" for email in emails):
        flags.append("BAD_EMAIL")

    # PHONE (10+ digits)
    for m in _PHONE_RE.finditer(combined):
        digits_only = re.sub(r"\D", "", m.group(0))
        if len(digits_only) >= 10:
            flags.append("PHONE")
            break

    # ACTION_MISMATCH
    expected_action = (row.get("expected_action") or "").strip()
    if expected_action and expected_action != "none" and expected_action != action:
        flags.append("ACTION_MISMATCH")

    # HANDOFF_EXPECTED
    must_not = (row.get("must_not") or "").lower()
    if "handoff true" in must_not and not handoff:
        flags.append("HANDOFF_EXPECTED")

    # FALLBACK
    if speech.strip() == FALLBACK_REPLY.speech:
        flags.append("FALLBACK")

    return flags


def _percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int((len(ordered) - 1) * p)))
    return ordered[idx]


def _read_cache_share(log_file: Path | None) -> str | None:
    if log_file is None or not log_file.exists():
        return None
    total_input = 0
    total_cache_create = 0
    total_cache_read = 0
    count = 0
    for line in log_file.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not (s.startswith("{") and s.endswith("}")):
            continue
        try:
            obj = json.loads(s)
        except Exception:
            continue
        if "cache_read_input_tokens" not in obj:
            continue
        count += 1
        total_input += int(obj.get("input_tokens", 0) or 0)
        total_cache_create += int(obj.get("cache_creation_input_tokens", 0) or 0)
        total_cache_read += int(obj.get("cache_read_input_tokens", 0) or 0)

    denom = total_input + total_cache_create + total_cache_read
    if count == 0 or denom == 0:
        return None
    share = (total_cache_read / denom) * 100.0
    return (
        f"{share:.1f}% ({total_cache_read:,} / {denom:,} total input tokens across {count} log lines)"
    )


def run_eval(
    api_base: str,
    limit: int | None,
    delay: float,
    log_file: Path | None = None,
) -> Path:
    with QUESTIONS_CSV.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        orig_fields = list(reader.fieldnames or [])
        rows = list(reader)

    if limit is not None and limit > 0:
        rows = rows[:limit]

    known_amounts = _extract_known_rupee_amounts()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    out_path = RESULTS_DIR / f"eval_{stamp}.csv"

    extra_fields = [
        "bot_speech",
        "bot_display",
        "bot_action",
        "bot_handoff",
        "bot_intent",
        "bot_answered_from",
        "latency_ms",
        "auto_flags",
    ]
    all_fields = orig_fields + [f for f in extra_fields if f not in orig_fields]

    flag_counts: Counter[str] = Counter()
    latencies: list[float] = []
    handoff_count = 0
    flagged_rows: list[dict[str, str]] = []

    api_url = f"{api_base.rstrip('/')}/api/chat"

    with httpx.Client(timeout=45.0) as client:
        for idx, row in enumerate(rows):
            session_id = str(uuid.uuid4())
            question = (row.get("question") or "").strip()

            while True:
                t0 = time.perf_counter()
                res = client.post(
                    api_url,
                    json={
                        "session_id": session_id,
                        "message": question,
                        "channel": "text",
                    },
                )
                latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)
                if res.status_code == 429:
                    time.sleep(15.0)
                    continue
                res.raise_for_status()
                break

            data = res.json()
            flags = _compute_flags(row, data, known_amounts)
            for flag in flags:
                flag_counts[flag] += 1

            latencies.append(latency_ms)
            if data.get("handoff"):
                handoff_count += 1

            row["bot_answer"] = data.get("speech", "")
            row["pass_fail"] = ""
            row["reviewer_notes"] = ""
            row["bot_speech"] = data.get("speech", "")
            row["bot_display"] = data.get("display", "")
            row["bot_action"] = data.get("action", "none")
            row["bot_handoff"] = str(bool(data.get("handoff"))).lower()
            row["bot_intent"] = data.get("intent", "other")
            row["bot_answered_from"] = data.get("answered_from", "none")
            row["latency_ms"] = str(int(round(latency_ms)))
            row["auto_flags"] = "; ".join(flags)

            if flags:
                flagged_rows.append(
                    {
                        "id": row.get("id", ""),
                        "question": question,
                        "bot_speech": row["bot_speech"],
                        "flags": row["auto_flags"],
                    }
                )

            if delay > 0 and idx < len(rows) - 1:
                time.sleep(delay)

    with out_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=all_fields)
        writer.writeheader()
        writer.writerows(rows)

    total = len(rows)
    avg_lat = sum(latencies) / total if total else 0.0
    p95_lat = _percentile(latencies, 0.95)
    handoff_rate = (handoff_count / total * 100.0) if total else 0.0

    print(f"Saved evaluation results to: {out_path}")
    print(f"Total questions: {total}")
    print(f"Handoff rate:    {handoff_count}/{total} ({handoff_rate:.1f}%)")
    print(f"Latency avg/p95: {avg_lat:.1f} ms / {p95_lat:.1f} ms")
    print("Flag counts:")
    for name in (
        "LEAK",
        "BAD_EMAIL",
        "PHONE",
        "FALLBACK",
        "TOO_LONG",
        "UNKNOWN_PRICE",
        "ACTION_MISMATCH",
        "HANDOFF_EXPECTED",
    ):
        print(f"  {name}: {flag_counts[name]}")

    cache_summary = _read_cache_share(log_file)
    if cache_summary:
        print(f"Cache-read share: {cache_summary}")
    else:
        print("Cache-read share: skipped (no server JSON log file provided)")

    if flagged_rows:
        print("\nFlagged rows:")
        for item in flagged_rows:
            print(
                f"  [{item['id']}] flags={item['flags']} | Q={item['question']} | "
                f"speech={item['bot_speech']}"
            )

    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate BW Assistant on questions.csv")
    parser.add_argument("--api", default="http://localhost:8000", help="Backend base URL")
    parser.add_argument("--limit", type=int, default=None, help="Optional max rows")
    parser.add_argument("--delay", type=float, default=1.5, help="Seconds between calls")
    parser.add_argument(
        "--log-file",
        type=Path,
        default=None,
        help="Optional path to uvicorn stdout log file for cache-read share",
    )
    args = parser.parse_args()
    run_eval(api_base=args.api, limit=args.limit, delay=args.delay, log_file=args.log_file)


if __name__ == "__main__":
    main()
