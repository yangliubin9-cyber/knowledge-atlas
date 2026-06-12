from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants import APP_SETTINGS_SINGLETON_ID
from app.models import AppSettings


class SettingsRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_or_create(self) -> AppSettings:
        row = await self._session.get(AppSettings, APP_SETTINGS_SINGLETON_ID)
        if row is None:
            row = AppSettings(id=APP_SETTINGS_SINGLETON_ID)
            self._session.add(row)
            await self._session.flush()
        return row

    async def update(self, **fields) -> AppSettings:
        row = await self.get_or_create()
        for key, value in fields.items():
            setattr(row, key, value)
        await self._session.flush()
        return row
