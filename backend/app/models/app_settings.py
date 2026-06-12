from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, utcnow


class AppSettings(Base):
    """单行设置表（id 固定为 'singleton'）。"""

    __tablename__ = "app_settings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default="singleton")
    default_provider_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    default_model: Mapped[str | None] = mapped_column(String(200), nullable=True)
    embedding_provider_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    embedding_model: Mapped[str | None] = mapped_column(String(200), nullable=True)
    retrieval_top_k: Mapped[int | None] = mapped_column(Integer, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )
