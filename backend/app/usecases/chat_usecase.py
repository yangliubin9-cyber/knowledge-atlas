"""chat usecase：知识库检索 + LLM 流式回答（SSE 行生成器）。

SSE 事件顺序：meta -> delta(多次) -> sources -> done；出错发 error。
"""
from __future__ import annotations

import asyncio
import json

import structlog

from app import constants
from app.core.config import Settings
from app.core.errors import AppError, ensure_found
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.settings_repo import SettingsRepository
from app.repositories.wiki_repo import WikiRepository
from app.services.vector_db.base import VectorDBAdapter
from app.usecases.llm_support import resolve_chat, resolve_embedding

logger = structlog.get_logger("chat")


def sse(obj: dict) -> str:
    return f"data: {json.dumps(obj, ensure_ascii=False)}\n\n"


def extract_keywords(text: str, limit: int = 5) -> list[str]:
    import re

    tokens = re.findall(r"[\w一-鿿]{2,}", text)
    seen: list[str] = []
    for token in tokens:
        if token not in seen:
            seen.append(token)
        if len(seen) >= limit:
            break
    return seen


SYSTEM_PROMPT_TEMPLATE = """你是个人知识库助手。请优先基于以下知识库内容回答用户问题，并在回答中自然引用来源（用页面标题）。
如果知识库内容不足以回答，请明确说明后再给出你的一般性回答。

知识库内容：
{context}
"""


class ChatUsecase:
    def __init__(self, session_factory, settings: Settings, vector_db: VectorDBAdapter):
        self._session_factory = session_factory
        self._settings = settings
        self._vector_db = vector_db

    async def ensure_conversation(self, conversation_id: str) -> None:
        async with self._session_factory() as session:
            ensure_found(
                await ConversationRepository(session).get(conversation_id),
                constants.CONVERSATION_NOT_FOUND,
                f"conversation not found: {conversation_id}",
            )

    async def stream_reply(
        self,
        conversation_id: str,
        content: str,
        provider_id: str | None,
        model: str | None,
        use_knowledge_base: bool,
    ):
        log = logger.bind(conversation_id=conversation_id)
        title_task: asyncio.Task | None = None
        try:
            async with self._session_factory() as session:
                conv_repo = ConversationRepository(session)
                conversation = await conv_repo.get(conversation_id)
                if conversation is None:
                    yield sse({"type": "error", "code": constants.CONVERSATION_NOT_FOUND,
                               "message": "conversation not found"})
                    return

                user_msg = await conv_repo.add_message(conversation_id, role="user", content=content)
                await session.commit()
                yield sse({"type": "meta", "conversation_id": conversation_id, "user_message_id": user_msg.id})

                provider, client, model_name = await resolve_chat(
                    session, self._settings, provider_id, model
                )

                # 检索上下文
                context_blocks: list[str] = []
                citations: list[dict] = []
                if use_knowledge_base:
                    context_blocks, citations = await self._retrieve(session, content)

                history = await conv_repo.list_messages(
                    conversation_id, limit=constants.CHAT_HISTORY_LIMIT
                )
                # 首条用户消息：流式开始前预启动标题生成，收尾处 await
                user_count = sum(1 for m in history if m.role == "user")
                if user_count == 1:
                    title_task = asyncio.create_task(self._make_title(client, model_name, content))

                messages: list[dict] = []
                if context_blocks:
                    messages.append({
                        "role": "system",
                        "content": SYSTEM_PROMPT_TEMPLATE.format(context="\n\n---\n\n".join(context_blocks)),
                    })
                messages.extend({"role": m.role, "content": m.content} for m in history)

                # 流式回答
                answer_parts: list[str] = []
                async for delta in client.chat_stream(messages, model_name):
                    answer_parts.append(delta)
                    yield sse({"type": "delta", "content": delta})
                answer = "".join(answer_parts)

                yield sse({"type": "sources", "items": citations})

                assistant_msg = await conv_repo.add_message(
                    conversation_id,
                    role="assistant",
                    content=answer,
                    model=model_name,
                    provider_id=provider.id,
                    citations=citations,
                )

                # 首条用户消息后自动生成会话标题（_make_title 内部异常已走截断兜底）
                title = conversation.title
                if title_task is not None:
                    title = await title_task
                    conversation.title = title
                await session.commit()

                yield sse({"type": "done", "message_id": assistant_msg.id, "conversation_title": title})
        except AppError as exc:
            if title_task is not None and not title_task.done():
                title_task.cancel()
            yield sse({"type": "error", "code": exc.code, "message": exc.message})
        except Exception as exc:
            if title_task is not None and not title_task.done():
                title_task.cancel()
            log.exception("chat_stream_failed")
            yield sse({"type": "error", "code": constants.INTERNAL_ERROR,
                       "message": f"chat failed: {str(exc)[:200]}"})

    async def _retrieve(self, session, query: str) -> tuple[list[str], list[dict]]:
        wiki_repo = WikiRepository(session)
        app_settings = await SettingsRepository(session).get_or_create()
        top_k = app_settings.retrieval_top_k or self._settings.RETRIEVAL_TOP_K

        blocks: list[str] = []
        pages: list = []

        # 1) 向量检索
        emb = await resolve_embedding(session, self._settings)
        if emb is not None:
            try:
                client, emb_model = emb
                vector = (await client.embed([query], emb_model))[0]
                hits = await self._vector_db.search(
                    self._settings.vector_chunks_collection, vector, top_k
                )
                source_ids: list[str] = []
                for hit in hits:
                    payload = hit.payload or {}
                    text = str(payload.get("text") or "")[: constants.CONTEXT_SNIPPET_MAX_CHARS]
                    title = str(payload.get("title") or "未知来源")
                    if text:
                        blocks.append(f"[文档片段·{title}]\n{text}")
                    sid = payload.get("source_id")
                    if sid and sid not in source_ids:
                        source_ids.append(str(sid))
                pages.extend(await wiki_repo.list_refs_by_source_ids(source_ids))
            except Exception as exc:
                logger.warning("vector_retrieval_failed_fallback_ilike", error=str(exc)[:200])

        # 2) 降级：wiki 页 ILIKE 关键词
        if not blocks:
            found = await wiki_repo.search_ilike(extract_keywords(query), limit=top_k)
            pages.extend(found)
            blocks.extend(
                f"[Wiki·{p.title}]\n{p.content[: constants.CONTEXT_SNIPPET_MAX_CHARS]}" for p in found
            )

        # 3) 始终附总览页
        overview = await wiki_repo.get_by_slug(constants.OVERVIEW_SLUG)
        if overview is not None:
            blocks.append(f"[Wiki 总览]\n{overview.content[: constants.OVERVIEW_MAX_CHARS]}")

        # 引用去重（排除 index / lint-report）
        citations: list[dict] = []
        seen: set[str] = set()
        for page in pages:
            if page.slug in constants.SYSTEM_WIKI_SLUGS or page.slug in seen:
                continue
            seen.add(page.slug)
            citations.append({"slug": page.slug, "title": page.title})
            if len(citations) >= top_k:
                break
        return blocks, citations

    @staticmethod
    async def _make_title(client, model: str, content: str) -> str:
        try:
            raw = await client.chat(
                [{"role": "user",
                  "content": "为下面这条用户消息生成一个不超过 20 个字的简短会话标题，只输出标题本身：\n\n"
                             f"{content[: constants.TITLE_SOURCE_MAX_CHARS]}"}],
                model,
            )
            title = raw.strip().strip('"').strip("「」『』").splitlines()[0].strip()
            return title[: constants.TITLE_MAX_CHARS] or content[: constants.TITLE_FALLBACK_MAX_CHARS]
        except Exception:
            return content[: constants.TITLE_FALLBACK_MAX_CHARS]
