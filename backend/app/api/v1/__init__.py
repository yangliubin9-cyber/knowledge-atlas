"""/api/v1 路由聚合。"""
from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import conversations, llm_providers, settings, sources, stats, wiki

api_router = APIRouter()
api_router.include_router(llm_providers.router)
api_router.include_router(conversations.router)
api_router.include_router(sources.router)
api_router.include_router(wiki.router)
api_router.include_router(stats.router)
api_router.include_router(settings.router)
