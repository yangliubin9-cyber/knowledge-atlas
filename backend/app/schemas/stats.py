from __future__ import annotations

from pydantic import BaseModel


class StatsOut(BaseModel):
    sources: int
    wiki_pages: int
    conversations: int
    providers: int
