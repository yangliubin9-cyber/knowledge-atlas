"""LLM 供应商管理 usecase。"""
from __future__ import annotations

import time

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app import constants
from app.core.config import Settings
from app.core.errors import AppError
from app.core.security import decrypt_secret, encrypt_secret, mask_secret
from app.models import LLMProvider
from app.repositories.llm_provider_repo import LLMProviderRepository
from app.schemas.llm_provider import ProviderCreate, ProviderOut, ProviderTestResult, ProviderUpdate
from app.services.llm import detect_provider_type
from app.usecases.llm_support import build_client, get_provider_or_404


class ProviderUsecase:
    def __init__(self, session: AsyncSession, settings: Settings):
        self._session = session
        self._settings = settings
        self._repo = LLMProviderRepository(session)

    def _to_out(self, provider: LLMProvider) -> ProviderOut:
        try:
            plain = decrypt_secret(provider.api_key_encrypted, self._settings.APP_SECRET_KEY)
        except ValueError:
            plain = ""
        out = ProviderOut.model_validate(provider)
        out.api_key = mask_secret(plain)
        return out

    async def _get_or_404(self, provider_id: str) -> LLMProvider:
        return await get_provider_or_404(self._repo, provider_id)

    async def list(self) -> list[ProviderOut]:
        providers = await self._repo.list()
        return [self._to_out(p) for p in providers]

    async def get(self, provider_id: str) -> ProviderOut:
        return self._to_out(await self._get_or_404(provider_id))

    async def create(self, payload: ProviderCreate) -> ProviderOut:
        provider_type: str = payload.type
        if provider_type == constants.PROVIDER_TYPE_AUTO:
            provider_type = await detect_provider_type(payload.base_url or "", payload.api_key or "")
        if payload.is_default:
            await self._repo.clear_default()
        provider = await self._repo.create(
            name=payload.name,
            type=provider_type,
            base_url=payload.base_url or "",
            api_key_encrypted=encrypt_secret(payload.api_key, self._settings.APP_SECRET_KEY),
            models=payload.models,
            default_model=payload.default_model,
            embedding_model=payload.embedding_model,
            is_default=payload.is_default,
            enabled=payload.enabled,
        )
        await self._session.commit()
        return self._to_out(provider)

    async def update(self, provider_id: str, payload: ProviderUpdate) -> ProviderOut:
        provider = await self._get_or_404(provider_id)
        fields = payload.model_dump(exclude_unset=True)
        requested_type = fields.pop("type", None)
        new_api_key: str | None = None
        if "api_key" in fields:
            new_api_key = fields.pop("api_key") or ""
            fields["api_key_encrypted"] = encrypt_secret(new_api_key, self._settings.APP_SECRET_KEY)
        if requested_type is not None and requested_type != constants.PROVIDER_TYPE_AUTO:
            # 显式指定具体类型（高级用法）：直接生效，跳过探测
            fields["type"] = requested_type
        else:
            # 'auto' / 未传：base_url 或 api_key 有变时按新连接信息重新探测
            base_url_changed = "base_url" in fields and (fields["base_url"] or "") != (provider.base_url or "")
            if base_url_changed or new_api_key is not None:
                effective_base_url = fields.get("base_url", provider.base_url) or ""
                if new_api_key is not None:
                    effective_api_key = new_api_key
                else:
                    try:
                        effective_api_key = decrypt_secret(provider.api_key_encrypted, self._settings.APP_SECRET_KEY)
                    except ValueError:
                        effective_api_key = ""
                fields["type"] = await detect_provider_type(effective_base_url, effective_api_key)
        if fields.get("is_default"):
            await self._repo.clear_default()
        provider = await self._repo.update(provider, **fields)
        await self._session.commit()
        return self._to_out(provider)

    async def delete(self, provider_id: str) -> None:
        provider = await self._get_or_404(provider_id)
        await self._repo.delete(provider)
        await self._session.commit()

    async def test(self, provider_id: str) -> ProviderTestResult:
        provider = await self._get_or_404(provider_id)
        client = build_client(provider, self._settings)
        start = time.perf_counter()
        try:
            await client.test_connection(provider.default_model)
        except Exception as exc:
            return ProviderTestResult(
                ok=False,
                latency_ms=round((time.perf_counter() - start) * 1000.0, 1),
                error=str(exc)[:300],
            )
        return ProviderTestResult(ok=True, latency_ms=round((time.perf_counter() - start) * 1000.0, 1))

    async def refresh_models(self, provider_id: str) -> ProviderOut:
        provider = await self._get_or_404(provider_id)
        client = build_client(provider, self._settings)
        try:
            models = await client.list_models()
        except Exception as exc:
            raise AppError(constants.PROVIDER_TEST_FAILED, f"failed to list models: {str(exc)[:200]}",
                           status.HTTP_502_BAD_GATEWAY) from exc
        provider = await self._repo.update(provider, models=models)
        await self._session.commit()
        return self._to_out(provider)
