"""Object Storage 统一接口。"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ObjectInfo:
    key: str
    size: int
    last_modified: datetime


class ObjectStorageAdapter(ABC):
    @abstractmethod
    async def put_object(self, key: str, data: bytes, content_type: str | None = None) -> None: ...

    @abstractmethod
    async def get_object(self, key: str) -> bytes: ...

    @abstractmethod
    async def delete_object(self, key: str) -> None: ...

    @abstractmethod
    async def object_exists(self, key: str) -> bool: ...

    @abstractmethod
    async def list_objects(self, prefix: str = "") -> list[ObjectInfo]: ...

    @abstractmethod
    async def health_check(self) -> None: ...
