from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import UTCDateTime


class ConversationCreate(BaseModel):
    title: str | None = Field(default=None, max_length=500)


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    created_at: UTCDateTime
    updated_at: UTCDateTime


class MessageCreate(BaseModel):
    content: str = Field(min_length=1)
    provider_id: str | None = None
    model: str | None = None
    use_knowledge_base: bool = True


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    conversation_id: str
    role: str
    content: str
    model: str | None
    provider_id: str | None
    citations: list[dict]
    created_at: UTCDateTime
