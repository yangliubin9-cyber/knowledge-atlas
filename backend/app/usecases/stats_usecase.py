"""统计 usecase。"""
from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Conversation, LLMProvider, Source, WikiPage
from app.schemas.stats import StatsOut


class StatsUsecase:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get(self) -> StatsOut:
        # 4 个 COUNT 合并为一条 SQL（标量子查询），单次往返
        stmt = select(
            select(func.count(Source.id)).scalar_subquery().label("sources"),
            select(func.count(WikiPage.id)).scalar_subquery().label("wiki_pages"),
            select(func.count(Conversation.id)).scalar_subquery().label("conversations"),
            select(func.count(LLMProvider.id)).scalar_subquery().label("providers"),
        )
        row = (await self._session.execute(stmt)).one()
        return StatsOut(
            sources=row.sources,
            wiki_pages=row.wiki_pages,
            conversations=row.conversations,
            providers=row.providers,
        )
