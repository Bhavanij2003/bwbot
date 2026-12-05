"""Pydantic request/response schemas and bot reply validation/sanitization."""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

ALLOWED_ACTIONS = frozenset(
    {
        "none",
        "open_book_a_tour",
        "open_contact",
        "open_request_quote",
        "open_sign_up",
        "open_sign_in",
        "open_support",
        "open_memberships",
        "open_spaces",
        "open_community",
        "open_careers",
        "open_faq",
        "email_support",
    }
)

ALLOWED_ANSWERED_FROM = frozenset({"overrides", "core", "sop", "live", "none"})

_MARKDOWN_STRIP_RE = re.compile(r"[*#|`]+")
_WHITESPACE_RE = re.compile(r"\s+")


class ChatRequest(BaseModel):
    """Incoming chat turn payload from the widget or API client."""

    session_id: str = Field(..., min_length=8, max_length=64)
    message: str = Field(..., min_length=1, max_length=1000)
    channel: Literal["voice", "text"] = "text"

    @field_validator("session_id", mode="before")
    @classmethod
    def strip_session_id(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("message", mode="before")
    @classmethod
    def strip_message(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip()
        return value


class ResetRequest(BaseModel):
    """Request body for clearing a session's conversation history."""

    session_id: str = Field(..., min_length=8, max_length=64)

    @field_validator("session_id", mode="before")
    @classmethod
    def strip_session_id(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.strip()
        return value


class BotReply(BaseModel):
    """Validated structured reply produced by the LLM."""

    speech: str
    display: str = ""
    action: str = "none"
    suggestions: list[str] = Field(default_factory=list)
    handoff: bool = False
    intent: str = "other"
    answered_from: str = "none"

    @field_validator("speech", mode="before")
    @classmethod
    def clean_speech(cls, value: Any) -> str:
        if not isinstance(value, str):
            raise ValueError("speech must be a string")
        cleaned = _MARKDOWN_STRIP_RE.sub("", value)
        cleaned = _WHITESPACE_RE.sub(" ", cleaned).strip()
        if not cleaned:
            raise ValueError("speech must be non-empty")
        return cleaned

    @field_validator("display", mode="before")
    @classmethod
    def normalize_display(cls, value: Any) -> str:
        if value is None:
            return ""
        return str(value).strip()

    @field_validator("action", mode="before")
    @classmethod
    def validate_action(cls, value: Any) -> str:
        if isinstance(value, str):
            candidate = value.strip()
            if candidate in ALLOWED_ACTIONS:
                return candidate
        return "none"

    @field_validator("answered_from", mode="before")
    @classmethod
    def validate_answered_from(cls, value: Any) -> str:
        if isinstance(value, str):
            candidate = value.strip()
            if candidate in ALLOWED_ANSWERED_FROM:
                return candidate
        return "none"

    @field_validator("suggestions", mode="before")
    @classmethod
    def validate_suggestions(cls, value: Any) -> list[str]:
        if not isinstance(value, list):
            return []
        cleaned: list[str] = []
        for item in value:
            if not isinstance(item, str):
                continue
            text = _WHITESPACE_RE.sub(" ", item).strip()[:60]
            if text:
                cleaned.append(text)
            if len(cleaned) >= 3:
                break
        return cleaned

    @field_validator("handoff", mode="before")
    @classmethod
    def normalize_handoff(cls, value: Any) -> bool:
        if value is None:
            return False
        return bool(value)

    @field_validator("intent", mode="before")
    @classmethod
    def normalize_intent(cls, value: Any) -> str:
        if isinstance(value, str) and value.strip():
            return value.strip()
        return "other"


class ChatResponse(BotReply):
    """API response returned by POST /api/chat."""

    session_id: str
