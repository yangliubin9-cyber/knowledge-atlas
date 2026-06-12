"""Google Cloud Storage 对象存储适配器（provider: google-storage）。

档位     : B 档 —— 未经真实实例验证，交付前需在客户环境实测。
SDK      : google-cloud-storage（pip install google-cloud-storage）
配置字段 : OBJECT_STORAGE_BUCKET /
           OBJECT_STORAGE_ACCESS_KEY（特殊语义：service account JSON 凭证文件路径；
           为空时走 ADC 默认凭证链，凭证路径可由 GOOGLE_APPLICATION_CREDENTIALS
           环境变量提供）/
           OBJECT_STORAGE_ENDPOINT（可空；非空时作 api_endpoint，用于私有代理）/
           OBJECT_STORAGE_SECRET_KEY、OBJECT_STORAGE_REGION（未使用）
已知限制 :
- 不支持 HMAC key 直连（google-cloud-storage 原生客户端不接受 HMAC 凭证对）。
- 同步 SDK，所有调用统一包 asyncio.to_thread。
- blob.updated 可能为 None（极少数情况下），此时回退为 epoch 0。
"""

from __future__ import annotations

import asyncio
import importlib
from datetime import datetime, timezone
from typing import Any, Callable, TypeVar

from .base import ObjectInfo, ObjectStorageAdapter

_T = TypeVar("_T")

_EPOCH = datetime.fromtimestamp(0, tz=timezone.utc)


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（Google Cloud Storage provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


class Adapter(ObjectStorageAdapter):
    """GCS 适配器：storage.Client，懒初始化并缓存。"""

    _PROVIDER: str = "Google Cloud Storage"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    @property
    def _bucket_name(self) -> str:
        return str(self._settings.OBJECT_STORAGE_BUCKET)

    def _get_client(self) -> Any:
        if self._client is None:
            storage = _require("google.cloud.storage", "google-cloud-storage")
            s = self._settings
            credentials_path = str(
                getattr(s, "OBJECT_STORAGE_ACCESS_KEY", "") or ""
            )
            endpoint = str(getattr(s, "OBJECT_STORAGE_ENDPOINT", "") or "")
            client_options: dict[str, Any] | None = None
            if endpoint:
                client_options = {"api_endpoint": endpoint}
            if credentials_path:
                # ACCESS_KEY 语义：service account JSON 文件路径
                self._client = storage.Client.from_service_account_json(
                    credentials_path, client_options=client_options
                )
            else:
                # ADC：GOOGLE_APPLICATION_CREDENTIALS 环境变量 / GCE metadata
                self._client = storage.Client(client_options=client_options)
        return self._client

    def _get_bucket(self) -> Any:
        return self._get_client().bucket(self._bucket_name)

    async def _run(self, fn: Callable[[], _T], op: str) -> _T:
        try:
            return await asyncio.to_thread(fn)
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(f"{self._PROVIDER} {op} 失败：{exc}") from exc

    # ------------------------------------------------------------- 接口实现
    async def put_object(
        self, key: str, data: bytes, content_type: str | None = None
    ) -> None:
        def _do() -> None:
            blob = self._get_bucket().blob(key)
            blob.upload_from_string(
                data, content_type=content_type or "application/octet-stream"
            )

        await self._run(_do, f"put_object({key})")

    async def get_object(self, key: str) -> bytes:
        def _do() -> bytes:
            blob = self._get_bucket().blob(key)
            return blob.download_as_bytes()

        return await self._run(_do, f"get_object({key})")

    async def delete_object(self, key: str) -> None:
        def _do() -> None:
            blob = self._get_bucket().blob(key)
            blob.delete()

        await self._run(_do, f"delete_object({key})")

    async def object_exists(self, key: str) -> bool:
        def _do() -> bool:
            blob = self._get_bucket().blob(key)
            return bool(blob.exists())

        return await self._run(_do, f"object_exists({key})")

    async def list_objects(self, prefix: str = "") -> list[ObjectInfo]:
        def _do() -> list[ObjectInfo]:
            client = self._get_client()
            out: list[ObjectInfo] = []
            for blob in client.list_blobs(self._bucket_name, prefix=prefix):
                out.append(
                    ObjectInfo(
                        key=str(blob.name),
                        size=int(blob.size or 0),
                        last_modified=blob.updated or _EPOCH,
                    )
                )
            return out

        return await self._run(_do, f"list_objects(prefix={prefix!r})")

    async def health_check(self) -> None:
        def _do() -> None:
            client = self._get_client()
            client.get_bucket(self._bucket_name)

        await self._run(_do, "health_check")
