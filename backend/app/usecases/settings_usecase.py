"""应用设置 usecase（app_settings 单行表）。

GET/PATCH 响应附带两个只读字段（取自 env Settings，不可 PATCH）：
upload_allowed_extensions / upload_max_size_mb。
"""
from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.models import AppSettings
from app.repositories.llm_provider_repo import LLMProviderRepository
from app.repositories.settings_repo import SettingsRepository
from app.schemas.settings import AppSettingsOut, AppSettingsPatch
from app.usecases.llm_support import get_provider_or_404


class SettingsUsecase:
    def __init__(self, session: AsyncSession, settings: Settings):
        self._session = session
        self._settings = settings
        self._repo = SettingsRepository(session)

    def _to_out(self, row: AppSettings) -> AppSettingsOut:
        out = AppSettingsOut.model_validate(row)
        out.upload_allowed_extensions = self._settings.upload_allowed_extensions
        out.upload_max_size_mb = self._settings.UPLOAD_MAX_SIZE_MB
        return out

    async def get(self) -> AppSettingsOut:
        row = await self._repo.get_or_create()
        await self._session.commit()
        return self._to_out(row)

    async def patch(self, payload: AppSettingsPatch) -> AppSettingsOut:
        fields = payload.model_dump(exclude_unset=True)
        provider_repo = LLMProviderRepository(self._session)
        for key in ("default_provider_id", "embedding_provider_id"):
            provider_id = fields.get(key)
            if provider_id:
                await get_provider_or_404(provider_repo, provider_id)
        row = await self._repo.update(**fields)
        await self._session.commit()
        return self._to_out(row)
