"""repo 层冒烟测试（sqlite+aiosqlite 内存库）。"""
from __future__ import annotations

from app.repositories.settings_repo import SettingsRepository
from app.repositories.wiki_repo import WikiRepository


async def test_wiki_upsert_and_search(sqlite_session_factory):
    async with sqlite_session_factory() as session:
        repo = WikiRepository(session)
        await repo.upsert(slug="python", title="Python", kind="concept",
                          content="Python 是一种编程语言", source_id="src-1")
        # 同 slug upsert 合并 source_ids
        page = await repo.upsert(slug="python", title="Python 语言", kind="concept",
                                 content="更新后的内容", source_id="src-2")
        await session.commit()
        assert page.source_ids == ["src-1", "src-2"]
        assert await repo.count() == 1

        found = await repo.search_ilike(["python"], limit=5)
        assert len(found) == 1 and found[0].slug == "python"

        by_source = await repo.list_by_source_id("src-1")
        assert len(by_source) == 1


async def test_app_settings_singleton(sqlite_session_factory):
    async with sqlite_session_factory() as session:
        repo = SettingsRepository(session)
        row = await repo.get_or_create()
        assert row.id == "singleton"
        await repo.update(retrieval_top_k=8)
        await session.commit()
        row2 = await repo.get_or_create()
        assert row2.retrieval_top_k == 8
