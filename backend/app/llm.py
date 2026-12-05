"""Anthropic Claude client, JSON reply parsing, repair, retries, and request logging."""

from __future__ import annotations

import hashlib
import json
import re
import time
from datetime import datetime, timezone
from typing import Any

import anthropic

from app.config import settings
from app.schemas import BotReply

RETRY_DELAYS = (1.0, 3.0)
REPAIR_USER_PROMPT = (
    "Your previous reply was not valid JSON. "
    "Reply again with only the JSON object described in section 5."
)

FALLBACK_REPLY = BotReply(
    speech=(
        "Sorry, I couldn't answer that just now. "
        "You can email support@b-w.ai or use the Contact page."
    ),
    display="",
    action="open_contact",
    suggestions=[],
    handoff=True,
    intent="other",
    answered_from="none",
)

_CODE_FENCE_RE = re.compile(r"```(?:json)?\s*([\s\S]*?)\s*```", re.IGNORECASE)
_client: anthropic.Anthropic | None = None


def get_anthropic_client() -> anthropic.Anthropic:
    """Return a lazy singleton Anthropic client with 30s timeout."""
    global _client
    if _client is None:
        _client = anthropic.Anthropic(
            api_key=settings.ANTHROPIC_API_KEY,
            timeout=30.0,
            max_retries=0,
        )
    return _client


def parse_reply(text: str) -> BotReply:
    """Strip optional code fences, extract outermost JSON object, and validate."""
    if not text or not text.strip():
        raise ValueError("Empty model response")

    cleaned = text.strip()
    fence_match = _CODE_FENCE_RE.search(cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("No JSON object found in model response")

    payload = json.loads(cleaned[start : end + 1])
    if not isinstance(payload, dict):
        raise ValueError("JSON root must be an object")

    return BotReply.model_validate(payload)


def _is_retryable_error(exc: Exception) -> bool:
    if isinstance(exc, (anthropic.RateLimitError, anthropic.APITimeoutError, TimeoutError)):
        return True
    if isinstance(exc, anthropic.InternalServerError):
        return True
    if isinstance(exc, anthropic.APIStatusError):
        return exc.status_code == 429 or exc.status_code >= 500
    return False


def _extract_text(response: Any) -> str:
    parts: list[str] = []
    for block in getattr(response, "content", []) or []:
        if getattr(block, "type", None) == "text" or hasattr(block, "text"):
            text_val = getattr(block, "text", None)
            if isinstance(text_val, str):
                parts.append(text_val)
    return "\n".join(parts).strip()


def _extract_usage(response: Any) -> dict[str, int]:
    usage = getattr(response, "usage", None)
    if usage is None:
        return {
            "input_tokens": 0,
            "output_tokens": 0,
            "cache_creation_input_tokens": 0,
            "cache_read_input_tokens": 0,
        }
    return {
        "input_tokens": int(getattr(usage, "input_tokens", 0) or 0),
        "output_tokens": int(getattr(usage, "output_tokens", 0) or 0),
        "cache_creation_input_tokens": int(
            getattr(usage, "cache_creation_input_tokens", 0) or 0
        ),
        "cache_read_input_tokens": int(
            getattr(usage, "cache_read_input_tokens", 0) or 0
        ),
    }


def _call_with_retries(
    client: Any,
    static_prompt: str,
    turn_prompt: str,
    messages: list[dict[str, str]],
) -> Any:
    system_blocks = [
        {
            "type": "text",
            "text": static_prompt,
            "cache_control": {"type": "ephemeral"},
        },
        {
            "type": "text",
            "text": turn_prompt,
        },
    ]

    last_exc: Exception | None = None
    extra_kwargs: dict[str, Any] = {"thinking": {"type": "between_tools"}}
    for attempt in range(len(RETRY_DELAYS) + 1):
        try:
            return client.messages.create(
                model=settings.CLAUDE_MODEL,
                max_tokens=settings.MAX_OUTPUT_TOKENS,
                system=system_blocks,
                messages=messages,
                **extra_kwargs,
            )
        except anthropic.BadRequestError as exc:
            if extra_kwargs and "thinking" in str(exc).lower():
                extra_kwargs = {}
                return client.messages.create(
                    model=settings.CLAUDE_MODEL,
                    max_tokens=settings.MAX_OUTPUT_TOKENS,
                    system=system_blocks,
                    messages=messages,
                )
            raise
        except Exception as exc:
            last_exc = exc
            if attempt < len(RETRY_DELAYS) and _is_retryable_error(exc):
                time.sleep(RETRY_DELAYS[attempt])
                continue
            raise

    assert last_exc is not None
    raise last_exc


def _log_request(
    *,
    session_id: str,
    reply: BotReply,
    latency_ms: int,
    usage_totals: dict[str, int],
    sop_chunks_used: int,
    repaired: bool,
    fallback: bool,
    user_message: str,
) -> None:
    record: dict[str, Any] = {
        "time": datetime.now(timezone.utc).isoformat(),
        "session_id": hashlib.sha256(session_id.encode("utf-8")).hexdigest()[:12],
        "intent": reply.intent,
        "answered_from": reply.answered_from,
        "handoff": reply.handoff,
        "action": reply.action,
        "latency_ms": latency_ms,
        "input_tokens": usage_totals["input_tokens"],
        "output_tokens": usage_totals["output_tokens"],
        "cache_creation_input_tokens": usage_totals["cache_creation_input_tokens"],
        "cache_read_input_tokens": usage_totals["cache_read_input_tokens"],
        "sop_chunks_used": sop_chunks_used,
        "repaired": repaired,
        "fallback": fallback,
    }
    if settings.LOG_MESSAGES:
        record["message"] = user_message
    print(json.dumps(record, ensure_ascii=False), flush=True)


def generate_reply(
    *,
    session_id: str,
    static_prompt: str,
    turn_prompt: str,
    history: list[dict[str, str]],
    user_message: str,
    sop_chunks_used: int,
    client: Any | None = None,
) -> tuple[BotReply, str]:
    """Call Claude with prompt caching, JSON repair, retries, and fallback."""
    active_client = client or get_anthropic_client()
    started = time.perf_counter()

    usage_totals = {
        "input_tokens": 0,
        "output_tokens": 0,
        "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 0,
    }
    repaired = False
    fallback = False

    messages = [*history, {"role": "user", "content": user_message}]
    reply: BotReply | None = None
    raw_text = ""

    try:
        response = _call_with_retries(
            active_client, static_prompt, turn_prompt, messages
        )
        for key, val in _extract_usage(response).items():
            usage_totals[key] += val

        raw_text = _extract_text(response)
        try:
            reply = parse_reply(raw_text)
        except Exception:
            repaired = True
            repair_messages = [
                *messages,
                {"role": "assistant", "content": raw_text},
                {"role": "user", "content": REPAIR_USER_PROMPT},
            ]
            repair_response = _call_with_retries(
                active_client, static_prompt, turn_prompt, repair_messages
            )
            for key, val in _extract_usage(repair_response).items():
                usage_totals[key] += val
            raw_text = _extract_text(repair_response)
            reply = parse_reply(raw_text)
    except Exception:
        reply = FALLBACK_REPLY
        raw_text = FALLBACK_REPLY.model_dump_json()
        fallback = True

    if reply is None:
        reply = FALLBACK_REPLY
        raw_text = FALLBACK_REPLY.model_dump_json()
        fallback = True

    latency_ms = int((time.perf_counter() - started) * 1000)
    _log_request(
        session_id=session_id,
        reply=reply,
        latency_ms=latency_ms,
        usage_totals=usage_totals,
        sop_chunks_used=sop_chunks_used,
        repaired=repaired,
        fallback=fallback,
        user_message=user_message,
    )
    return reply, raw_text
