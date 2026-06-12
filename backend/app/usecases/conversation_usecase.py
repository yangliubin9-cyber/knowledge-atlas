"""会话 CRUD usecase。"""
from __future__ import annotations

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app import constants
from app.core.errors import AppError
from app.models import Conversation, Message
from app.repositories.conversation_repo import ConversationRepository


class ConversationUsecase:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._repo = ConversationRepository(session)

    async def _get_or_404(self, conversation_id: str) -> Conversation:
        conversation = await self._repo.get(conversation_id)
        if conversation is None:
            raise AppError(constants.CONVERSATION_NOT_FOUND,
                           f"conversation not found: {conversation_id}", status.HTTP_404_NOT_FOUND)
        return conversation

    async def list(self) -> tuple[list[Conversation], int]:
        items = await self._repo.list()
        return items, len(items)

    async def get(self, conversation_id: str) -> Conversation:
        return await self._get_or_404(conversation_id)

    async def create(self, title: str | None) -> Conversation:
        conversation = await self._repo.create(title=title or constants.DEFAULT_CONVERSATION_TITLE)
        await self._session.commit()
        return conversation

    async def delete(self, conversation_id: str) -> None:
        conversation = await self._get_or_404(conversation_id)
        await self._repo.delete(conversation)
        await self._session.commit()

    async def list_messages(self, conversation_id: str) -> tuple[list[Message], int]:
        await self._get_or_404(conversation_id)
        messages = await self._repo.list_messages(conversation_id)
        return messages, len(messages)
