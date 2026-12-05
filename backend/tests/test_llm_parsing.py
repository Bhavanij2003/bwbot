"""Unit tests for LLM reply parsing, sanitization, repair, and fallback."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from app.llm import FALLBACK_REPLY, generate_reply, parse_reply


def _mock_response(text: str, *, input_tokens: int = 10, output_tokens: int = 5):
    return SimpleNamespace(
        content=[SimpleNamespace(type="text", text=text)],
        usage=SimpleNamespace(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=20,
        ),
    )


def test_parse_reply_clean_json() -> None:
    raw = json.dumps(
        {
            "speech": "A day pass is ₹500 plus GST.",
            "display": "",
            "action": "open_book_a_tour",
            "suggestions": ["Book a tour", "Meeting rooms"],
            "handoff": False,
            "intent": "pricing",
            "answered_from": "core",
        }
    )
    reply = parse_reply(raw)
    assert reply.speech == "A day pass is ₹500 plus GST."
    assert reply.action == "open_book_a_tour"
    assert reply.answered_from == "core"


def test_parse_reply_code_fences_and_surrounding_text() -> None:
    fenced = (
        "Here is the answer:\n```json\n"
        '{"speech":"We are open Monday to Saturday.","display":"","action":"none",'
        '"suggestions":["Book a tour"],"handoff":false,"intent":"visit","answered_from":"core"}'
        "\n```\nLet me know if you need more."
    )
    reply = parse_reply(fenced)
    assert reply.speech == "We are open Monday to Saturday."
    assert reply.intent == "visit"

    prose_wrapped = (
        'Sure! {"speech":"Tap Contact to reach us.","action":"open_contact"} Hope that helps.'
    )
    reply2 = parse_reply(prose_wrapped)
    assert reply2.speech == "Tap Contact to reach us."
    assert reply2.action == "open_contact"


def test_parse_reply_normalizes_unknown_action_suggestions_and_markdown() -> None:
    raw = json.dumps(
        {
            "speech": "**Hello** `#member` | `test`   here",
            "action": "open_invalid_page",
            "suggestions": [
                "One",
                "Two",
                "Three",
                "Four should be dropped",
            ],
            "answered_from": "something_weird",
        }
    )
    reply = parse_reply(raw)
    assert reply.action == "none"
    assert reply.answered_from == "none"
    assert len(reply.suggestions) == 3
    assert reply.suggestions == ["One", "Two", "Three"]
    assert "*" not in reply.speech
    assert "#" not in reply.speech
    assert "|" not in reply.speech
    assert "`" not in reply.speech
    assert reply.speech == "Hello member test here"


def test_generate_reply_repairs_once_then_falls_back_on_double_failure(
    capsys: pytest.CaptureFixture[str],
) -> None:
    calls: list[list[dict[str, str]]] = []

    class FakeMessages:
        def create(self, **kwargs):
            calls.append(kwargs["messages"])
            return _mock_response("not valid json at all")

    fake_client = SimpleNamespace(messages=FakeMessages())

    reply, _ = generate_reply(
        session_id="session-12345678",
        static_prompt="static",
        turn_prompt="turn",
        history=[],
        user_message="Hello?",
        sop_chunks_used=0,
        client=fake_client,
    )

    assert len(calls) == 2
    assert reply.speech == FALLBACK_REPLY.speech
    assert reply.action == "open_contact"
    assert reply.handoff is True
    assert reply.answered_from == "none"

    log_line = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert log_line["repaired"] is True
    assert log_line["fallback"] is True
    assert "Hello?" not in json.dumps(log_line)
