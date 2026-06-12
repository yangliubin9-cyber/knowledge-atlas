from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.schemas.common import UTCDateTime


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    original_filename: str
    object_key: str
    mime_type: str | None
    size_bytes: int
    status: str
    error_message: str | None
    summary: str | None
    created_at: UTCDateTime
    updated_at: UTCDateTime
