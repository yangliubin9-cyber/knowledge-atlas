"""wiki usecase：页面查询 + LLM 巡检（lint：矛盾/孤页/缺口）。"""
from __future__ import annotations

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app import constants
from app.core.config import Settings
from app.core.errors import AppError
from app.models import WikiPage
from app.repositories.wiki_repo import WikiRepository
from app.usecases.llm_support import resolve_chat

LINT_PROMPT = """你是个人知识库（LLM-Wiki）的质量巡检员。以下是知识库全部页面的清单与摘要：

{pages}

请输出一份 markdown 巡检报告（中文），包含三节：
## 矛盾
页面之间互相冲突的描述（指出 slug）；没有则写"未发现"。
## 孤页
没有被其他页面引用、也不引用其他页面的孤立页面；没有则写"未发现"。
## 缺口
知识库明显缺失、值得补充的主题；没有则写"未发现"。
只输出报告正文。"""


class WikiUsecase:
    def __init__(self, session: AsyncSession, settings: Settings):
        self._session = session
        self._settings = settings
        self._repo = WikiRepository(session)

    async def list(self, kind: str | None) -> tuple[list[WikiPage], int]:
        pages = await self._repo.list(kind=kind)
        return pages, len(pages)

    async def get_by_slug(self, slug: str) -> WikiPage:
        page = await self._repo.get_by_slug(slug)
        if page is None:
            raise AppError(constants.WIKI_PAGE_NOT_FOUND, f"wiki page not found: {slug}",
                           status.HTTP_404_NOT_FOUND)
        return page

    async def lint(self) -> tuple[str, str]:
        """LLM 巡检全部页面，报告存为 slug=lint-report 的 wiki 页。返回 (slug, report)。"""
        pages = await self._repo.list()
        pages = [p for p in pages if p.slug != constants.LINT_REPORT_SLUG]
        if not pages:
            report = "# Wiki 巡检报告\n\n知识库为空，无可巡检内容。"
        else:
            _, client, model = await resolve_chat(self._session, self._settings)
            lines = [
                f"- [{p.slug}] ({p.kind}) {p.title}: {p.content[:300].replace(chr(10), ' ')}"
                for p in pages
            ]
            report = await client.chat(
                [{"role": "user", "content": LINT_PROMPT.format(pages="\n".join(lines))}], model
            )
        await self._repo.upsert(
            slug=constants.LINT_REPORT_SLUG,
            title="Wiki 巡检报告",
            kind="concept",
            content=report,
        )
        await self._session.commit()
        return constants.LINT_REPORT_SLUG, report
