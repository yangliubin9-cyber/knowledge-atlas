"""统计 usecase。"""
from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.conversation_repo import ConversationRepository
from app.repositories.llm_provider_repo import LLMProviderRepository
from app.repositories.source_repo import SourceRepository
from app.repositories.wiki_repo import WikiRepository
from app.schemas.stats import StatsOut


class StatsUsecase:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get(self) -> StatsOut:
        return StatsOut(
            sources=await SourceRepository(self._session).count(),
            wiki_pages=await WikiRepository(self._session).count(),
            conversations=await ConversationRepository(self._session).count(),
            providers=await LLMProviderRepository(self._session).count(),
        )
