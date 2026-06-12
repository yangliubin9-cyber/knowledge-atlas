from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.schemas.common import UTCDateTime


class WikiPageListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    title: str
    kind: str
    updated_at: UTCDateTime


class WikiPageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    slug: str
    title: str
    kind: str
    content: str
    source_ids: list[str]
    created_at: UTCDateTime
    updated_at: UTCDateTime


class WikiLintResult(BaseModel):
    slug: str
    title: str
    report: str
