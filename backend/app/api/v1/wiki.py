from __future__ import annotations

from fastapi import APIRouter, Query

from app.api.v1.deps import WikiUC
from app.schemas.common import ListResponse
from app.schemas.wiki import WikiLintResult, WikiPageListItem, WikiPageOut

router = APIRouter(tags=["wiki"])


@router.get("/wiki-pages", response_model=ListResponse[WikiPageListItem])
async def list_wiki_pages(usecase: WikiUC, kind: str | None = Query(default=None)):
    items = await usecase.list(kind)
    return ListResponse(items=items, total=len(items))


@router.get("/wiki-pages/{slug}", response_model=WikiPageOut)
async def get_wiki_page(slug: str, usecase: WikiUC):
    return await usecase.get_by_slug(slug)


@router.post("/wiki/lint", response_model=WikiLintResult)
async def lint_wiki(usecase: WikiUC):
    slug, report = await usecase.lint()
    return WikiLintResult(slug=slug, title="Wiki 巡检报告", report=report)
