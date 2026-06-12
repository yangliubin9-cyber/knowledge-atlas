from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Source


class SourceRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list(self) -> list[Source]:
        result = await self._session.execute(select(Source).order_by(Source.created_at.desc()))
        return list(result.scalars().all())

    async def get(self, source_id: str) -> Source | None:
        return await self._session.get(Source, source_id)

    async def count(self) -> int:
        return (await self._session.execute(select(func.count(Source.id)))).scalar_one()

    async def create(self, **fields) -> Source:
        source = Source(**fields)
        self._session.add(source)
        await self._session.flush()
        return source

    async def update(self, source: Source, **fields) -> Source:
        for key, value in fields.items():
            setattr(source, key, value)
        await self._session.flush()
        return source

    async def delete(self, source: Source) -> None:
        await self._session.delete(source)
        await self._session.flush()
