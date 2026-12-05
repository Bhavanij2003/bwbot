"""API endpoint tests with mocked LLM responses."""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app, rate_limiter
from app.schemas import BotReply
from app.sessions import session_store


@pytest.fixture(autouse=True)
def _reset_state() -> None:
    rate_limiter.reset()
    session_store.clear("sess-test-123456")
    yield
    rate_limiter.reset()
    session_store.clear("sess-test-123456")


def test_health_and_config_have_no_secrets() -> None:
    with TestClient(app) as client:
        health_res = client.get("/api/health")
        assert health_res.status_code == 200
        health_body = health_res.json()
        assert health_body["status"] == "ok"
        assert "model" in health_body
        assert health_body["core_chars"] > 1000

        cfg_res = client.get("/api/config")
        assert cfg_res.status_code == 200
        cfg = cfg_res.json()
        assert cfg["assistant_name"] == "BW Assistant"
        assert cfg["logo"] == "/brand/logo.png"
        assert "demo_label" not in cfg
        for key in cfg:
            assert "key" not in key.lower()
            assert "secret" not in key.lower()

        logo_res = client.get("/brand/logo.png")
        assert logo_res.status_code == 200

        root_res = client.get("/")
        assert root_res.status_code == 200
        assert "/widget/bw-assistant.js" in root_res.text


def test_chat_validation_rate_limit_and_reset() -> None:
    mock_reply = BotReply(
        speech="You can book a tour anytime.",
        action="open_book_a_tour",
        suggestions=["Book a tour"],
        handoff=False,
        intent="visit",
        answered_from="core",
    )

    with TestClient(app) as client:
        # 1,001-char message -> 422 without calling model
        with patch("app.chat_service.generate_reply") as mock_gen:
            res_422 = client.post(
                "/api/chat",
                json={
                    "session_id": "sess-test-123456",
                    "message": "a" * 1001,
                    "channel": "text",
                },
            )
            assert res_422.status_code == 422
            mock_gen.assert_not_called()

        # 21 quick requests from one IP -> at least one 429
        fake_pb = type(
            "PB",
            (),
            {
                "build_static": lambda self: "static prompt",
                "build_turn": lambda self, **kw: "turn prompt",
            },
        )()
        with (
            patch(
                "app.chat_service.ChatService.get_prompt_builder",
                return_value=fake_pb,
            ),
            patch(
                "app.chat_service.generate_reply",
                return_value=(mock_reply, json.dumps(mock_reply.model_dump())),
            ),
        ):
            statuses = []
            for idx in range(21):
                res = client.post(
                    "/api/chat",
                    json={
                        "session_id": "sess-test-123456",
                        "message": f"Hello {idx}",
                        "channel": "text",
                    },
                )
                statuses.append(res.status_code)

            assert statuses[:20] == [200] * 20
            assert statuses[20] == 429
            assert res.json()["detail"] == (
                "Too many messages. Please wait a minute and try again."
            )

        # Reset clears history
        assert len(session_store.get_history("sess-test-123456")) > 0
        reset_res = client.post(
            "/api/reset", json={"session_id": "sess-test-123456"}
        )
        assert reset_res.status_code == 200
        assert reset_res.json() == {"ok": True}
        assert session_store.get_history("sess-test-123456") == []
