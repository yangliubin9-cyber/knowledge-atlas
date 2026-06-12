"""应用设置 usecase（app_settings 单行表）。"""
from __future__ import annotations

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app import constants
from app.core.errors import AppError
from app.models import AppSettings
from app.repositories.llm_provider_repo import LLMProviderRepository
from app.repositories.settings_repo import SettingsRepository
from app.schemas.settings import AppSettingsPatch


class SettingsUsecase:
    def __init__(self, session: AsyncSession):
        self._session = session
        self._repo = SettingsRepository(session)

    async def get(self) -> AppSettings:
        row = await self._repo.get_or_create()
        await self._session.commit()
        return row

    async def patch(self, payload: AppSettingsPatch) -> AppSettings:
        fields = payload.model_dump(exclude_unset=True)
        provider_repo = LLMProviderRepository(self._session)
        for key in ("default_provider_id", "embedding_provider_id"):
            provider_id = fields.get(key)
            if provider_id:
                if await provider_repo.get(provider_id) is None:
                    raise AppError(constants.PROVIDER_NOT_FOUND,
                                   f"llm provider not found: {provider_id}", status.HTTP_404_NOT_FOUND)
        row = await self._repo.update(**fields)
        await self._session.commit()
        return row
