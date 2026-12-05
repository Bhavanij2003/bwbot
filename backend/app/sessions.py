"""Thread-safe in-memory conversation history store with TTL and LRU cap."""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field


@dataclass
class _SessionEntry:
    messages: list[dict[str, str]] = field(default_factory=list)
    last_user_message: str | None = None
    last_active: float = field(default_factory=time.monotonic)


class SessionStore:
    """In-memory session store keeping the last N exchanges with idle expiry."""

    def __init__(
        self,
        max_messages: int = 12,
        ttl_seconds: float = 1800.0,
        max_sessions: int = 1000,
    ) -> None:
        self._max_messages = max_messages
        self._ttl_seconds = ttl_seconds
        self._max_sessions = max_sessions
        self._sessions: OrderedDict[str, _SessionEntry] = OrderedDict()
        self._lock = threading.Lock()

    def _purge_expired(self, now: float) -> None:
        expired = [
            sid
            for sid, entry in self._sessions.items()
            if (now - entry.last_active) > self._ttl_seconds
        ]
        for sid in expired:
            del self._sessions[sid]

    def get_history(self, session_id: str) -> list[dict[str, str]]:
        """Return a copy of the session's message history, purging expired sessions."""
        now = time.monotonic()
        with self._lock:
            self._purge_expired(now)
            entry = self._sessions.get(session_id)
            if entry is None:
                return []
            entry.last_active = now
            self._sessions.move_to_end(session_id)
            return [dict(m) for m in entry.messages]

    def get_previous_user_message(self, session_id: str) -> str | None:
        """Return the previous user message for retrieval context, if any."""
        now = time.monotonic()
        with self._lock:
            self._purge_expired(now)
            entry = self._sessions.get(session_id)
            if entry is None:
                return None
            return entry.last_user_message

    def add_exchange(
        self, session_id: str, user_message: str, assistant_raw_text: str
    ) -> None:
        """Append a user/assistant exchange, trimming to max_messages and max_sessions."""
        now = time.monotonic()
        with self._lock:
            self._purge_expired(now)
            entry = self._sessions.get(session_id)
            if entry is None:
                while len(self._sessions) >= self._max_sessions:
                    self._sessions.popitem(last=False)
                entry = _SessionEntry()
                self._sessions[session_id] = entry
            else:
                self._sessions.move_to_end(session_id)

            entry.messages.append({"role": "user", "content": user_message})
            entry.messages.append({"role": "assistant", "content": assistant_raw_text})
            if len(entry.messages) > self._max_messages:
                entry.messages = entry.messages[-self._max_messages :]
            entry.last_user_message = user_message
            entry.last_active = now

    def clear(self, session_id: str) -> None:
        """Delete a session's history."""
        with self._lock:
            self._sessions.pop(session_id, None)


session_store = SessionStore()
