from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.deps import SettingsUC
from app.schemas.settings import AppSettingsOut, AppSettingsPatch

router = APIRouter(tags=["settings"])


@router.get("/settings", response_model=AppSettingsOut)
async def get_app_settings(usecase: SettingsUC):
    return await usecase.get()


@router.patch("/settings", response_model=AppSettingsOut)
async def patch_app_settings(payload: AppSettingsPatch, usecase: SettingsUC):
    return await usecase.patch(payload)
