"""Orchestrates retrieval, prompt building, LLM call, and session storage."""

from __future__ import annotations

from app.config import settings
from app.knowledge_loader import Knowledge
from app.live_data import get_live_data
from app.llm import generate_reply
from app.prompt_builder import PromptBuilder
from app.retriever import build_query, format_for_prompt, retrieve
from app.schemas import ChatRequest, ChatResponse
from app.sessions import SessionStore, session_store


class ChatService:
    """Stateful chat orchestrator holding loaded knowledge and prompt builder."""

    def __init__(
        self,
        knowledge: Knowledge | None = None,
        store: SessionStore | None = None,
    ) -> None:
        self.knowledge = knowledge or Knowledge()
        self.store = store or session_store
        self._prompt_builder: PromptBuilder | None = None

    def get_prompt_builder(self) -> PromptBuilder:
        """Lazily construct PromptBuilder so app startup isn't coupled to prompt splitting."""
        if self._prompt_builder is None:
            self._prompt_builder = PromptBuilder(knowledge=self.knowledge)
        return self._prompt_builder

    def reload(self) -> None:
        """Reload knowledge files and reset the cached PromptBuilder."""
        self.knowledge.reload()
        self._prompt_builder = None

    def answer(self, req: ChatRequest) -> ChatResponse:
        """Process a user chat turn and return the validated ChatResponse."""
        history = self.store.get_history(req.session_id)
        previous_user_msg = self.store.get_previous_user_message(req.session_id)

        retrieval_query = build_query(req.message, previous_user_msg)
        chunks = retrieve(retrieval_query, k=settings.SOP_CHUNKS_PER_QUESTION)
        sop_context = format_for_prompt(chunks)
        live_data = get_live_data(intent="", message=req.message)

        builder = self.get_prompt_builder()
        static_prompt = builder.build_static()
        turn_prompt = builder.build_turn(
            channel=req.channel,
            sop_context=sop_context,
            live_data=live_data,
        )

        reply, raw_assistant_text = generate_reply(
            session_id=req.session_id,
            static_prompt=static_prompt,
            turn_prompt=turn_prompt,
            history=history,
            user_message=req.message,
            sop_chunks_used=len(chunks),
        )

        self.store.add_exchange(req.session_id, req.message, raw_assistant_text)
        return ChatResponse(session_id=req.session_id, **reply.model_dump())


chat_service = ChatService()
