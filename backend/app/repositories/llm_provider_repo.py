from __future__ import annotations

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import LLMProvider


class LLMProviderRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list(self) -> list[LLMProvider]:
        result = await self._session.execute(select(LLMProvider).order_by(LLMProvider.created_at))
        return list(result.scalars().all())

    async def get(self, provider_id: str) -> LLMProvider | None:
        return await self._session.get(LLMProvider, provider_id)

    async def count(self) -> int:
        return (await self._session.execute(select(func.count(LLMProvider.id)))).scalar_one()

    async def clear_default(self) -> None:
        await self._session.execute(update(LLMProvider).values(is_default=False))

    async def create(self, **fields) -> LLMProvider:
        provider = LLMProvider(**fields)
        self._session.add(provider)
        await self._session.flush()
        return provider

    async def update(self, provider: LLMProvider, **fields) -> LLMProvider:
        for key, value in fields.items():
            setattr(provider, key, value)
        await self._session.flush()
        return provider

    async def delete(self, provider: LLMProvider) -> None:
        await self._session.delete(provider)
        await self._session.flush()

    async def get_default(self) -> LLMProvider | None:
        """优先 is_default 且 enabled；否则任意 enabled（按创建时间）。"""
        result = await self._session.execute(
            select(LLMProvider)
            .where(LLMProvider.enabled.is_(True))
            .order_by(LLMProvider.is_default.desc(), LLMProvider.created_at)
            .limit(1)
        )
        return result.scalars().first()
