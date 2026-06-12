from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Conversation, Message


class ConversationRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list(self) -> list[Conversation]:
        result = await self._session.execute(select(Conversation).order_by(Conversation.updated_at.desc()))
        return list(result.scalars().all())

    async def get(self, conversation_id: str) -> Conversation | None:
        return await self._session.get(Conversation, conversation_id)

    async def count(self) -> int:
        return (await self._session.execute(select(func.count(Conversation.id)))).scalar_one()

    async def create(self, title: str) -> Conversation:
        conversation = Conversation(title=title)
        self._session.add(conversation)
        await self._session.flush()
        return conversation

    async def delete(self, conversation: Conversation) -> None:
        await self._session.delete(conversation)
        await self._session.flush()

    # ---- messages ----
    async def list_messages(self, conversation_id: str) -> list[Message]:
        result = await self._session.execute(
            select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at)
        )
        return list(result.scalars().all())

    async def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        model: str | None = None,
        provider_id: str | None = None,
        citations: list[dict] | None = None,
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            model=model,
            provider_id=provider_id,
            citations=citations or [],
        )
        self._session.add(message)
        await self._session.flush()
        return message

    async def count_messages(self, conversation_id: str, role: str | None = None) -> int:
        stmt = select(func.count(Message.id)).where(Message.conversation_id == conversation_id)
        if role:
            stmt = stmt.where(Message.role == role)
        return (await self._session.execute(stmt)).scalar_one()
