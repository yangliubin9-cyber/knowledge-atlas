"""local 对象存储适配器（双模）：

- filesystem 模式：直接读写 OBJECT_STORAGE_LOCAL_PATH 下的文件。
- minio 模式：boto3 以 S3 兼容协议连 OBJECT_STORAGE_ENDPOINT（boto3 为同步 SDK，
  全部调用包在 asyncio.to_thread 中执行）。
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from pathlib import Path

from app.services.object_storage.base import ObjectInfo, ObjectStorageAdapter


class LocalObjectStorageAdapter(ObjectStorageAdapter):
    def __init__(self, settings):
        self._settings = settings
        self._mode = settings.OBJECT_STORAGE_LOCAL_MODE
        if self._mode == "filesystem":
            self._root = Path(settings.OBJECT_STORAGE_LOCAL_PATH).resolve()
            self._root.mkdir(parents=True, exist_ok=True)
            self._s3 = None
        else:  # minio
            import boto3
            from botocore.config import Config

            self._root = None
            self._s3 = boto3.client(
                "s3",
                endpoint_url=settings.OBJECT_STORAGE_ENDPOINT or None,
                aws_access_key_id=settings.OBJECT_STORAGE_ACCESS_KEY or None,
                aws_secret_access_key=settings.OBJECT_STORAGE_SECRET_KEY or None,
                region_name=settings.OBJECT_STORAGE_REGION or "us-east-1",
                config=Config(s3={"addressing_style": "path"}, connect_timeout=5, read_timeout=30),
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

    def _ensure_bucket_sync(self) -> None:
        from botocore.exceptions import ClientError

        try:
            self._s3.head_bucket(Bucket=self._bucket)
        except ClientError as exc:
            code = exc.response.get("Error", {}).get("Code", "")
            if code in {"404", "NoSuchBucket"}:
                self._s3.create_bucket(Bucket=self._bucket)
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
            def _put() -> None:
                self._ensure_bucket_sync()
                kwargs = {"Bucket": self._bucket, "Key": key, "Body": data}
                if content_type:
                    kwargs["ContentType"] = content_type
                self._s3.put_object(**kwargs)

            await asyncio.to_thread(_put)

    async def get_object(self, key: str) -> bytes:
        if self._mode == "filesystem":
            path = self._path(key)

            def _read() -> bytes:
                if not path.is_file():
                    raise FileNotFoundError(f"object not found: {key}")
                return path.read_bytes()

            return await asyncio.to_thread(_read)

        def _get() -> bytes:
            resp = self._s3.get_object(Bucket=self._bucket, Key=key)
            return resp["Body"].read()

        return await asyncio.to_thread(_get)

    async def delete_object(self, key: str) -> None:
        if self._mode == "filesystem":
            path = self._path(key)

            def _delete() -> None:
                if path.is_file():
                    path.unlink()

            await asyncio.to_thread(_delete)
        else:
            await asyncio.to_thread(lambda: self._s3.delete_object(Bucket=self._bucket, Key=key))

    async def object_exists(self, key: str) -> bool:
        if self._mode == "filesystem":
            path = self._path(key)
            return await asyncio.to_thread(path.is_file)

        def _head() -> bool:
            from botocore.exceptions import ClientError

            try:
                self._s3.head_object(Bucket=self._bucket, Key=key)
                return True
            except ClientError as exc:
                if exc.response.get("Error", {}).get("Code") in {"404", "NoSuchKey", "NotFound"}:
                    return False
                raise

        return await asyncio.to_thread(_head)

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

        def _list_s3() -> list[ObjectInfo]:
            items: list[ObjectInfo] = []
            paginator = self._s3.get_paginator("list_objects_v2")
            for page in paginator.paginate(Bucket=self._bucket, Prefix=prefix):
                for obj in page.get("Contents", []):
                    items.append(
                        ObjectInfo(
                            key=obj["Key"],
                            size=int(obj["Size"]),
                            last_modified=obj["LastModified"],
                        )
                    )
            return items

        return await asyncio.to_thread(_list_s3)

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
