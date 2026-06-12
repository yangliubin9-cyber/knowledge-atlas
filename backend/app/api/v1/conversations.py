from __future__ import annotations

from fastapi import APIRouter, status
from fastapi.responses import StreamingResponse

from app.api.v1.deps import ChatUC, ConversationUC
from app.schemas.common import ListResponse
from app.schemas.conversation import ConversationCreate, ConversationOut, MessageCreate, MessageOut

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("", response_model=ListResponse[ConversationOut])
async def list_conversations(usecase: ConversationUC):
    items = await usecase.list()
    return ListResponse(items=items, total=len(items))


@router.post("", response_model=ConversationOut, status_code=status.HTTP_201_CREATED)
async def create_conversation(payload: ConversationCreate, usecase: ConversationUC):
    return await usecase.create(payload.title)


@router.get("/{conversation_id}", response_model=ConversationOut)
async def get_conversation(conversation_id: str, usecase: ConversationUC):
    return await usecase.get(conversation_id)


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(conversation_id: str, usecase: ConversationUC):
    await usecase.delete(conversation_id)


@router.get("/{conversation_id}/messages", response_model=ListResponse[MessageOut])
async def list_messages(conversation_id: str, usecase: ConversationUC):
    items = await usecase.list_messages(conversation_id)
    return ListResponse(items=items, total=len(items))


@router.post("/{conversation_id}/messages")
async def post_message(conversation_id: str, payload: MessageCreate, chat: ChatUC):
    """SSE 流：data: <json>，type 依次 meta -> delta* -> sources -> done；出错发 error。"""
    await chat.ensure_conversation(conversation_id)
    return StreamingResponse(
        chat.stream_reply(
            conversation_id=conversation_id,
            content=payload.content,
            provider_id=payload.provider_id,
            model=payload.model,
            use_knowledge_base=payload.use_knowledge_base,
        ),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
