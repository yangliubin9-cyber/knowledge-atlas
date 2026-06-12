from __future__ import annotations

from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import WikiPage


class WikiRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def list(self, kind: str | None = None) -> list[WikiPage]:
        stmt = select(WikiPage).order_by(WikiPage.updated_at.desc())
        if kind:
            stmt = stmt.where(WikiPage.kind == kind)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def list_meta(self) -> list:
        """只取 slug/kind/title 的轻量列表（ingest 提示词清单 / 总览重建用）。"""
        result = await self._session.execute(
            select(WikiPage.slug, WikiPage.kind, WikiPage.title).order_by(WikiPage.updated_at.desc())
        )
        return list(result.all())

    async def get_by_slug(self, slug: str) -> WikiPage | None:
        result = await self._session.execute(select(WikiPage).where(WikiPage.slug == slug))
        return result.scalars().first()

    async def count(self) -> int:
        return (await self._session.execute(select(func.count(WikiPage.id)))).scalar_one()

    async def upsert(
        self,
        slug: str,
        title: str,
        kind: str,
        content: str,
        source_id: str | None = None,
    ) -> WikiPage:
        page = await self.get_by_slug(slug)
        if page is None:
            page = WikiPage(slug=slug, title=title, kind=kind, content=content, source_ids=[])
            self._session.add(page)
        else:
            page.title = title
            page.kind = kind
            page.content = content
        if source_id:
            ids = list(page.source_ids or [])
            if source_id not in ids:
                ids.append(source_id)
                page.source_ids = ids
        await self._session.flush()
        return page

    async def delete(self, page: WikiPage) -> None:
        await self._session.delete(page)
        await self._session.flush()

    async def search_ilike(self, keywords: list[str], limit: int = 5) -> list[WikiPage]:
        """无 embedding 时的降级检索：title/content ILIKE 关键词。"""
        if not keywords:
            return []
        conditions = []
        for kw in keywords:
            pattern = f"%{kw}%"
            conditions.append(WikiPage.title.ilike(pattern))
            conditions.append(WikiPage.content.ilike(pattern))
        stmt = select(WikiPage).where(or_(*conditions)).order_by(WikiPage.updated_at.desc()).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def list_by_source_id(self, source_id: str) -> list[WikiPage]:
        """source_ids JSON 列表包含指定 id 的页面（cast 为字符串 LIKE，跨库兼容）。"""
        stmt = select(WikiPage).where(cast(WikiPage.source_ids, String).like(f'%{source_id}%'))
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def list_refs_by_source_ids(self, source_ids: list[str]) -> list:
        """批量按 source_id 取关联页面，只 select slug/title/source_ids（chat 引用用）。"""
        if not source_ids:
            return []
        conditions = [
            cast(WikiPage.source_ids, String).like(f"%{sid}%") for sid in source_ids
        ]
        stmt = select(WikiPage.slug, WikiPage.title, WikiPage.source_ids).where(or_(*conditions))
        result = await self._session.execute(stmt)
        return list(result.all())
