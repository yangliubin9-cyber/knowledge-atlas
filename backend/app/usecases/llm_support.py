"""usecase 层共享的 LLM 供应商解析逻辑（chat / embedding 双路径）。"""
from __future__ import annotations

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app import constants
from app.core.config import Settings
from app.core.errors import AppError, ensure_found
from app.core.security import decrypt_secret
from app.models import LLMProvider
from app.repositories.llm_provider_repo import LLMProviderRepository
from app.repositories.settings_repo import SettingsRepository
from app.services.llm import LLMClient, create_llm_client


def build_client(provider: LLMProvider, settings: Settings) -> LLMClient:
    api_key = decrypt_secret(provider.api_key_encrypted, settings.APP_SECRET_KEY)
    return create_llm_client(provider.type, provider.base_url, api_key)


async def get_provider_or_404(repo: LLMProviderRepository, provider_id: str) -> LLMProvider:
    """按 id 取 provider，不存在抛 404 AppError（usecase 层共享）。"""
    return ensure_found(
        await repo.get(provider_id),
        constants.PROVIDER_NOT_FOUND,
        f"llm provider not found: {provider_id}",
    )


async def resolve_chat(
    session: AsyncSession,
    settings: Settings,
    provider_id: str | None = None,
    model: str | None = None,
) -> tuple[LLMProvider, LLMClient, str]:
    """解析对话用 provider+client+model；解析不到抛 AppError。"""
    repo = LLMProviderRepository(session)
    app_settings = await SettingsRepository(session).get_or_create()

    provider: LLMProvider | None = None
    if provider_id:
        provider = await get_provider_or_404(repo, provider_id)
        if not provider.enabled:
            raise AppError(constants.CHAT_NO_PROVIDER, "selected provider is disabled",
                           status.HTTP_409_CONFLICT)
    elif app_settings.default_provider_id:
        candidate = await repo.get(app_settings.default_provider_id)
        if candidate is not None and candidate.enabled:
            provider = candidate
    if provider is None:
        provider = await repo.get_default()
    if provider is None:
        raise AppError(constants.CHAT_NO_PROVIDER, "no enabled llm provider configured",
                       status.HTTP_409_CONFLICT)

    resolved_model = model
    if not resolved_model and app_settings.default_provider_id == provider.id:
        resolved_model = app_settings.default_model
    if not resolved_model:
        resolved_model = provider.default_model
    if not resolved_model and provider.models:
        resolved_model = provider.models[0]
    if not resolved_model:
        raise AppError(constants.CHAT_NO_PROVIDER, f"provider {provider.name} has no model configured",
                       status.HTTP_409_CONFLICT)

    return provider, build_client(provider, settings), resolved_model


async def resolve_embedding(
    session: AsyncSession, settings: Settings
) -> tuple[LLMClient, str] | None:
    """解析 embedding 用 client+model；未配置返回 None（调用方降级）。

    按客户端能力（supports_embedding）过滤，不依赖 provider type 特判。
    """
    repo = LLMProviderRepository(session)
    app_settings = await SettingsRepository(session).get_or_create()

    # 1) app_settings 显式配置
    if app_settings.embedding_provider_id and app_settings.embedding_model:
        provider = await repo.get(app_settings.embedding_provider_id)
        if provider is not None and provider.enabled:
            client = build_client(provider, settings)
            if client.supports_embedding:
                return client, app_settings.embedding_model

    # 2) 任意 enabled 且配置了 embedding_model、客户端支持 embedding 的 provider
    for provider in await repo.list():
        if provider.enabled and provider.embedding_model:
            client = build_client(provider, settings)
            if client.supports_embedding:
                return client, provider.embedding_model
    return None
