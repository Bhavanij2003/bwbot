"""FastAPI application for BW Assistant."""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.chat_service import chat_service
from app.config import BRAND_DIR, WIDGET_DIR, settings
from app.embeddings import get_model
from app.retriever import _get_collection
from app.schemas import ChatRequest, ChatResponse, ResetRequest
from app.sessions import session_store


class RateLimiter:
    """Thread-safe sliding-window rate limiter for IP and session_id."""

    def __init__(
        self,
        ip_limit: int = 20,
        ip_window_seconds: float = 60.0,
        session_limit: int = 60,
        session_window_seconds: float = 3600.0,
    ) -> None:
        self.ip_limit = ip_limit
        self.ip_window = ip_window_seconds
        self.session_limit = session_limit
        self.session_window = session_window_seconds
        self._ip_hits: dict[str, deque[float]] = defaultdict(deque)
        self._session_hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, ip: str, session_id: str) -> bool:
        now = time.monotonic()
        with self._lock:
            ip_q = self._ip_hits[ip]
            while ip_q and (now - ip_q[0]) >= self.ip_window:
                ip_q.popleft()

            sess_q = self._session_hits[session_id]
            while sess_q and (now - sess_q[0]) >= self.session_window:
                sess_q.popleft()

            if len(ip_q) >= self.ip_limit or len(sess_q) >= self.session_limit:
                return False

            ip_q.append(now)
            sess_q.append(now)
            return True

    def reset(self) -> None:
        with self._lock:
            self._ip_hits.clear()
            self._session_hits.clear()


rate_limiter = RateLimiter()


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Load knowledge and warm up the embedding model at startup."""
    chat_service.knowledge.reload()
    get_model()
    yield


app = FastAPI(title="BW Assistant", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.mount(
    "/widget",
    StaticFiles(directory=str(WIDGET_DIR), check_dir=False),
    name="widget",
)


@app.get("/")
def root_page() -> FileResponse:
    return FileResponse(path=WIDGET_DIR / "index.html")


@app.get("/api/health")
def health() -> dict[str, Any]:
    collection = _get_collection()
    sop_chunks = collection.count() if collection is not None else 0
    return {
        "status": "ok",
        "model": settings.CLAUDE_MODEL,
        "sop_chunks": sop_chunks,
        "overrides_confirmed": chat_service.knowledge.overrides_count,
        "core_chars": len(chat_service.knowledge.core),
    }


@app.get("/api/config")
def public_config() -> dict[str, Any]:
    brand = chat_service.knowledge.brand
    logo_file = str(brand.get("logo_file") or "").strip()
    logo_url: str | None = None
    if logo_file:
        candidate = (BRAND_DIR / logo_file).resolve()
        if candidate.parent == BRAND_DIR.resolve() and candidate.is_file():
            logo_url = f"/brand/{logo_file}"

    return {
        "assistant_name": brand.get("assistant_name", "BW Assistant"),
        "greeting": brand.get("greeting", ""),
        "button_label": brand.get("button_label", "Tap to talk"),
        "primary_color": brand.get("primary_color", ""),
        "primary_text_color": brand.get("primary_text_color", ""),
        "accent_color": brand.get("accent_color", ""),
        "background_color": brand.get("background_color", ""),
        "font_family": brand.get("font_family", ""),
        "position": brand.get("position", "bottom-right"),
        "quick_suggestions": brand.get("quick_suggestions", []),
        "support_email": brand.get("support_email", ""),
        "links": brand.get("links", {}),
        "logo": logo_url,
    }


@app.get("/brand/{file_name}")
def get_brand_logo(file_name: str) -> FileResponse:
    logo_file = str(chat_service.knowledge.brand.get("logo_file") or "").strip()
    if not logo_file or file_name != logo_file:
        raise HTTPException(status_code=404, detail="Not found")

    target = (BRAND_DIR / logo_file).resolve()
    if target.parent != BRAND_DIR.resolve() or not target.is_file():
        raise HTTPException(status_code=404, detail="Not found")

    return FileResponse(path=target)


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest, request: Request) -> ChatResponse:
    client_ip = request.client.host if request.client else "unknown"
    if not rate_limiter.allow(client_ip, req.session_id):
        raise HTTPException(
            status_code=429,
            detail="Too many messages. Please wait a minute and try again.",
        )
    return chat_service.answer(req)


@app.post("/api/reset")
def reset_session(req: ResetRequest) -> dict[str, bool]:
    session_store.clear(req.session_id)
    return {"ok": True}


@app.post("/api/admin/reload")
def admin_reload(request: Request) -> dict[str, Any]:
    client_ip = request.client.host if request.client else ""
    if client_ip not in ("127.0.0.1", "::1"):
        raise HTTPException(status_code=403, detail="Forbidden")
    chat_service.reload()
    return {
        "ok": True,
        "overrides_confirmed": chat_service.knowledge.overrides_count,
    }
