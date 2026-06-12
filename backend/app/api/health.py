"""三探针 + /metrics（铁律五）。探针不鉴权、不挂 /api/v1 前缀。"""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, Request, Response

from app.constants import READY_CHECK_TIMEOUT_SECONDS
from app.core.observability import render_metrics

router = APIRouter()


@router.get("/healthz/live", include_in_schema=False)
async def live() -> dict:
    """进程存活，不查任何依赖。"""
    return {"status": "ok"}


@router.get("/healthz/startup", include_in_schema=False)
async def startup(request: Request, response: Response) -> dict:
    """初始化完成探针。"""
    started = bool(getattr(request.app.state, "started", False))
    if not started:
        response.status_code = 503
    return {"status": "ok" if started else "starting"}


async def _check(coro) -> str:
    try:
        await asyncio.wait_for(coro, timeout=READY_CHECK_TIMEOUT_SECONDS)
        return "up"
    except Exception as exc:
        return f"down: {type(exc).__name__}"


async def _check_db(state) -> None:
    """DB 探活走 database adapter 钩子（方言 SQL 差异由适配器处理）。"""
    async with state.engine.connect() as conn:
        await state.db_adapter.health_check(conn)


@router.get("/healthz/ready", include_in_schema=False)
async def ready(request: Request, response: Response) -> dict:
    """依赖就绪：DB / Redis / VectorDB。"""
    state = request.app.state
    results = await asyncio.gather(
        _check(_check_db(state)),
        _check(state.cache.health_check()),
        _check(state.vector_db.health_check()),
    )
    checks = {"database": results[0], "cache": results[1], "vector_db": results[2]}
    ok = all(v == "up" for v in checks.values())
    if not ok:
        response.status_code = 503
    return {"status": "ok" if ok else "degraded", "checks": checks}


@router.get("/metrics", include_in_schema=False)
async def metrics() -> Response:
    payload, content_type = render_metrics()
    return Response(content=payload, media_type=content_type)
