from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import UTCDateTime


class AppSettingsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    default_provider_id: str | None
    default_model: str | None
    embedding_provider_id: str | None
    embedding_model: str | None
    retrieval_top_k: int | None
    updated_at: UTCDateTime


class AppSettingsPatch(BaseModel):
    default_provider_id: str | None = None
    default_model: str | None = None
    embedding_provider_id: str | None = None
    embedding_model: str | None = None
    retrieval_top_k: int | None = Field(default=None, ge=1, le=50)
