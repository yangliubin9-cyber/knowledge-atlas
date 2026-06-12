from __future__ import annotations

from fastapi import APIRouter, status

from app.api.v1.deps import ProviderUC
from app.schemas.common import ListResponse
from app.schemas.llm_provider import ProviderCreate, ProviderOut, ProviderTestResult, ProviderUpdate

router = APIRouter(prefix="/llm-providers", tags=["llm-providers"])


@router.get("", response_model=ListResponse[ProviderOut])
async def list_providers(usecase: ProviderUC):
    items = await usecase.list()
    return ListResponse(items=items, total=len(items))


@router.post("", response_model=ProviderOut, status_code=status.HTTP_201_CREATED)
async def create_provider(payload: ProviderCreate, usecase: ProviderUC):
    return await usecase.create(payload)


@router.get("/{provider_id}", response_model=ProviderOut)
async def get_provider(provider_id: str, usecase: ProviderUC):
    return await usecase.get(provider_id)


@router.patch("/{provider_id}", response_model=ProviderOut)
async def update_provider(provider_id: str, payload: ProviderUpdate, usecase: ProviderUC):
    return await usecase.update(provider_id, payload)


@router.delete("/{provider_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_provider(provider_id: str, usecase: ProviderUC):
    await usecase.delete(provider_id)


@router.post("/{provider_id}/test", response_model=ProviderTestResult)
async def test_provider(provider_id: str, usecase: ProviderUC):
    return await usecase.test(provider_id)


@router.post("/{provider_id}/models/refresh", response_model=ProviderOut)
async def refresh_models(provider_id: str, usecase: ProviderUC):
    return await usecase.refresh_models(provider_id)
