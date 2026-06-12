from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.deps import StatsUC
from app.schemas.stats import StatsOut

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=StatsOut)
async def get_stats(usecase: StatsUC):
    return await usecase.get()
