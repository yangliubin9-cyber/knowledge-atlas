"""公共 schema 工具：UTC ISO8601(Z) 时间序列化、统一列表响应。"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Annotated, Generic, TypeVar

from pydantic import BaseModel, PlainSerializer


def to_iso_z(dt: datetime | None) -> str | None:
    """全部时间字段输出 UTC ISO8601，结尾 Z。naive 视为 UTC。"""
    if dt is None:
        return None
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt.isoformat(timespec="milliseconds") + "Z"


UTCDateTime = Annotated[datetime, PlainSerializer(to_iso_z, return_type=str)]

T = TypeVar("T")


class ListResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
