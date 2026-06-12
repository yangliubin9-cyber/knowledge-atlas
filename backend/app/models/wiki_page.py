from __future__ import annotations

from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class WikiPage(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "wiki_pages"

    slug: Mapped[str] = mapped_column(String(300), nullable=False, unique=True, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    # 'overview' | 'entity' | 'concept' | 'source-summary'
    kind: Mapped[str] = mapped_column(String(50), nullable=False, default="concept")
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")
    source_ids: Mapped[list] = mapped_column(JSON, nullable=False, default=list)
