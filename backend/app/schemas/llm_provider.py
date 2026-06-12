from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import UTCDateTime

ProviderType = Literal["openai-compatible", "anthropic"]


class ProviderCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    type: ProviderType
    base_url: str = ""
    api_key: str = ""
    models: list[str] = Field(default_factory=list)
    default_model: str | None = None
    embedding_model: str | None = None
    is_default: bool = False
    enabled: bool = True


class ProviderUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    type: ProviderType | None = None
    base_url: str | None = None
    api_key: str | None = None
    models: list[str] | None = None
    default_model: str | None = None
    embedding_model: str | None = None
    is_default: bool | None = None
    enabled: bool | None = None


class ProviderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    type: str
    base_url: str
    # 仅 mask 形式（sk-...abcd），禁回明文
    api_key: str = ""
    models: list[str]
    default_model: str | None
    embedding_model: str | None
    is_default: bool
    enabled: bool
    created_at: UTCDateTime
    updated_at: UTCDateTime


class ProviderTestResult(BaseModel):
    ok: bool
    latency_ms: float | None = None
    error: str | None = None
