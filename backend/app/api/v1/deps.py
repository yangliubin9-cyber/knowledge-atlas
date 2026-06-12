"""api/v1 依赖注入：session、settings、适配器、usecase 工厂。"""
from __future__ import annotations

from typing import Annotated, AsyncIterator

from fastapi import Depends, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import constants
from app.core.config import Settings
from app.core.errors import AppError
from app.usecases.chat_usecase import ChatUsecase
from app.usecases.conversation_usecase import ConversationUsecase
from app.usecases.ingest_usecase import IngestUsecase
from app.usecases.provider_usecase import ProviderUsecase
from app.usecases.settings_usecase import SettingsUsecase
from app.usecases.source_usecase import SourceUsecase
from app.usecases.stats_usecase import StatsUsecase
from app.usecases.wiki_usecase import WikiUsecase


def get_settings_dep(request: Request) -> Settings:
    return request.app.state.settings


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    factory = request.app.state.session_factory
    if factory is None:
        raise AppError(constants.INTERNAL_ERROR, "database not initialized",
                       status.HTTP_503_SERVICE_UNAVAILABLE)
    async with factory() as session:
        yield session


SettingsDep = Annotated[Settings, Depends(get_settings_dep)]
SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_provider_usecase(session: SessionDep, settings: SettingsDep) -> ProviderUsecase:
    return ProviderUsecase(session, settings)


def get_conversation_usecase(session: SessionDep) -> ConversationUsecase:
    return ConversationUsecase(session)


def get_source_usecase(request: Request, session: SessionDep, settings: SettingsDep) -> SourceUsecase:
    return SourceUsecase(session, settings, request.app.state.object_storage)


def get_wiki_usecase(session: SessionDep, settings: SettingsDep) -> WikiUsecase:
    return WikiUsecase(session, settings)


def get_stats_usecase(session: SessionDep) -> StatsUsecase:
    return StatsUsecase(session)


def get_settings_usecase(session: SessionDep, settings: SettingsDep) -> SettingsUsecase:
    return SettingsUsecase(session, settings)


def get_ingest_usecase(request: Request) -> IngestUsecase:
    """ingest 在 BackgroundTasks 中运行，必须用独立 session_factory（请求 session 已关闭）。"""
    state = request.app.state
    return IngestUsecase(state.session_factory, state.settings, state.object_storage, state.vector_db)


def get_chat_usecase(request: Request) -> ChatUsecase:
    """chat SSE 流跨请求生命周期，同样使用独立 session_factory。"""
    state = request.app.state
    return ChatUsecase(state.session_factory, state.settings, state.vector_db)


ProviderUC = Annotated[ProviderUsecase, Depends(get_provider_usecase)]
ConversationUC = Annotated[ConversationUsecase, Depends(get_conversation_usecase)]
SourceUC = Annotated[SourceUsecase, Depends(get_source_usecase)]
WikiUC = Annotated[WikiUsecase, Depends(get_wiki_usecase)]
StatsUC = Annotated[StatsUsecase, Depends(get_stats_usecase)]
SettingsUC = Annotated[SettingsUsecase, Depends(get_settings_usecase)]
IngestUC = Annotated[IngestUsecase, Depends(get_ingest_usecase)]
ChatUC = Annotated[ChatUsecase, Depends(get_chat_usecase)]
