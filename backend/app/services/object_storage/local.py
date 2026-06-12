"""local 对象存储适配器（双模）：

- filesystem 模式：直接读写 OBJECT_STORAGE_LOCAL_PATH 下的文件（本文件实现）。
- minio 模式：S3 兼容协议，内部委托 s3.Adapter（构造时注入 endpoint / path-style /
  region 兜底），本文件只保留 bucket 自动创建逻辑。
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from pathlib import Path

from app.services.object_storage.base import ObjectInfo, ObjectStorageAdapter
from app.services.object_storage.s3 import Adapter as S3Adapter


class LocalObjectStorageAdapter(ObjectStorageAdapter):
    def __init__(self, settings):
        self._settings = settings
        self._mode = settings.OBJECT_STORAGE_LOCAL_MODE
        if self._mode == "filesystem":
            self._root = Path(settings.OBJECT_STORAGE_LOCAL_PATH).resolve()
            self._root.mkdir(parents=True, exist_ok=True)
            self._delegate = None
        else:  # minio：S3 兼容协议，委托 s3.Adapter
            self._root = None
            self._delegate = S3Adapter(
                settings,
                endpoint=settings.OBJECT_STORAGE_ENDPOINT or None,
                region=settings.OBJECT_STORAGE_REGION or "us-east-1",
                path_style=True,
            )
            self._bucket = settings.OBJECT_STORAGE_BUCKET

    # ---- filesystem helpers ----
    def _path(self, key: str) -> Path:
        norm = key.replace("\\", "/").lstrip("/")
        if not norm or ".." in norm.split("/"):
            raise ValueError(f"illegal object key: {key!r}")
        path = (self._root / norm).resolve()
        if not str(path).startswith(str(self._root)):
            raise ValueError(f"object key escapes storage root: {key!r}")
        return path

    # ---- minio helpers ----
    def _ensure_bucket_sync(self) -> None:
        from botocore.exceptions import ClientError

        client = self._delegate._get_client()
        try:
            client.head_bucket(Bucket=self._bucket)
        except ClientError as exc:
            code = exc.response.get("Error", {}).get("Code", "")
            if code in {"404", "NoSuchBucket"}:
                client.create_bucket(Bucket=self._bucket)
            else:
                raise

    # ---- interface ----
    async def put_object(self, key: str, data: bytes, content_type: str | None = None) -> None:
        if self._mode == "filesystem":
            path = self._path(key)

            def _write() -> None:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)

            await asyncio.to_thread(_write)
        else:
            await asyncio.to_thread(self._ensure_bucket_sync)
            await self._delegate.put_object(key, data, content_type)

    async def get_object(self, key: str) -> bytes:
        if self._mode == "filesystem":
            path = self._path(key)

            def _read() -> bytes:
                if not path.is_file():
                    raise FileNotFoundError(f"object not found: {key}")
                return path.read_bytes()

            return await asyncio.to_thread(_read)
        return await self._delegate.get_object(key)

    async def delete_object(self, key: str) -> None:
        if self._mode == "filesystem":
            path = self._path(key)

            def _delete() -> None:
                if path.is_file():
                    path.unlink()

            await asyncio.to_thread(_delete)
        else:
            await self._delegate.delete_object(key)

    async def object_exists(self, key: str) -> bool:
        if self._mode == "filesystem":
            path = self._path(key)
            return await asyncio.to_thread(path.is_file)
        return await self._delegate.object_exists(key)

    async def list_objects(self, prefix: str = "") -> list[ObjectInfo]:
        if self._mode == "filesystem":
            def _list() -> list[ObjectInfo]:
                items: list[ObjectInfo] = []
                for path in sorted(self._root.rglob("*")):
                    if not path.is_file():
                        continue
                    key = path.relative_to(self._root).as_posix()
                    if prefix and not key.startswith(prefix):
                        continue
                    stat = path.stat()
                    items.append(
                        ObjectInfo(
                            key=key,
                            size=stat.st_size,
                            last_modified=datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc),
                        )
                    )
                return items

            return await asyncio.to_thread(_list)
        return await self._delegate.list_objects(prefix)

    async def health_check(self) -> None:
        if self._mode == "filesystem":
            def _check() -> None:
                self._root.mkdir(parents=True, exist_ok=True)
                probe = self._root / ".health"
                probe.write_bytes(b"ok")
                probe.unlink(missing_ok=True)

            await asyncio.to_thread(_check)
        else:
            await asyncio.to_thread(self._ensure_bucket_sync)


Adapter = LocalObjectStorageAdapter
