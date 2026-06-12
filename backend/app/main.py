"""FastAPI 入口：lifespan 初始化、全局中间件/异常处理、路由挂载。

- 启动期：fail-fast 配置校验 -> 适配器初始化 -> DB 连接重试 + startup_check。
- 表结构以 Alembic 为准（显式不 auto-create）；dev 便利：ENV=dev 且表不存在时
  create_all 并打 warning。ENV=test 跳过外部依赖连接（探针仍可探活）。
"""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.health import router as health_router
from app.api.v1 import api_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import setup_logging
from app.core.observability import RequestContextMiddleware
from app.models import Base
from app.services.cache import get_cache_adapter
from app.services.database import get_database_adapter
from app.services.llm.base import aclose_shared_client
from app.services.object_storage import get_object_storage_adapter
from app.services.vector_db import get_vector_db_adapter

logger = structlog.get_logger("main")


async def _connect_db_with_retry(app: FastAPI, db_adapter, settings) -> bool:
    """重试等待 DB；连上后跑 startup_check（校验失败 fail-fast），dev 自动建表。"""
    attempts = 30 if settings.ENV == "prod" else 3
    delay = 2.0 if settings.ENV == "prod" else 1.0
    for attempt in range(1, attempts + 1):
        try:
            async with app.state.engine.connect() as conn:
                await db_adapter.startup_check(conn)
            break
        except RuntimeError:
            # 字符集/时区校验不通过：配置错误，立即崩（铁律七 fail-fast）
            raise
        except Exception as exc:
            logger.warning("db_connect_retry", attempt=attempt, attempts=attempts,
                           error=f"{type(exc).__name__}: {str(exc)[:200]}")
            if attempt == attempts:
                logger.error("db_unavailable_degraded_start")
                return False
            await asyncio.sleep(delay)

    if settings.ENV == "dev":
        async with app.state.engine.connect() as conn:
            has_tables = await conn.run_sync(lambda sc: inspect(sc).has_table("llm_providers"))
            if not has_tables:
                logger.warning("dev_auto_create_all",
                               hint="tables missing; created via metadata. Use alembic for real migrations.")
                await conn.run_sync(Base.metadata.create_all)
                await conn.commit()
    return True


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    # 启动打印生效配置（SECRET 脱敏，铁律七）
    logger.info("effective_config", **settings.safe_dump())

    db_adapter = get_database_adapter(settings)
    app.state.settings = settings
    app.state.db_adapter = db_adapter
    app.state.engine = create_async_engine(db_adapter.get_async_url(), **db_adapter.engine_kwargs())
    app.state.session_factory = async_sessionmaker(app.state.engine, expire_on_commit=False)
    app.state.object_storage = get_object_storage_adapter(settings)
    app.state.vector_db = get_vector_db_adapter(settings)
    app.state.cache = get_cache_adapter(settings)
    app.state.db_ready = False
    app.state.started = False

    if settings.ENV != "test":
        app.state.db_ready = await _connect_db_with_retry(app, db_adapter, settings)

    app.state.started = True
    logger.info("startup_complete", db_ready=app.state.db_ready, env=settings.ENV)
    try:
        yield
    finally:
        await app.state.engine.dispose()
        try:
            await aclose_shared_client()
        except Exception:
            pass
        for adapter in (app.state.cache, app.state.vector_db):
            aclose = getattr(adapter, "aclose", None)
            if aclose is not None:
                try:
                    await aclose()
                except Exception:
                    pass
        logger.info("shutdown_complete")


def create_app() -> FastAPI:
    settings = get_settings()  # 配置非法时此处直接抛错（fail-fast）
    setup_logging(settings.LOG_LEVEL)

    app = FastAPI(
        title="knowledge-atlas backend",
        version="0.1.0",
        lifespan=lifespan,
    )

    register_exception_handlers(app)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-Id"],
    )
    # 最外层：X-Request-Id + JSON 请求日志 + Prometheus 指标
    app.add_middleware(RequestContextMiddleware)

    app.include_router(health_router)
    app.include_router(api_router, prefix="/api/v1")
    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=get_settings().BACKEND_PORT)
