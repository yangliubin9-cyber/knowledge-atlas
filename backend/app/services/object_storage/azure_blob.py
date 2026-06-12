"""Azure Blob Storage 对象存储适配器（provider: azure-blob）。

档位     : B 档 —— 未经真实实例验证，交付前需在客户环境实测。
SDK      : azure-storage-blob（pip install azure-storage-blob）
配置字段 : OBJECT_STORAGE_BUCKET（作 container 名）/
           OBJECT_STORAGE_ENDPOINT（两用：account_url 形如
           https://<account>.blob.core.windows.net，或完整连接串
           DefaultEndpointsProtocol=...;AccountKey=...）/
           OBJECT_STORAGE_ACCESS_KEY（作 account name）/
           OBJECT_STORAGE_SECRET_KEY（作 account key）/ OBJECT_STORAGE_REGION（未使用）
已知限制 :
- ENDPOINT 含 "AccountKey=" 或以 "DefaultEndpointsProtocol" 开头时按连接串解析，
  此时 ACCESS_KEY/SECRET_KEY 被忽略。
- 同步 SDK，所有调用统一包 asyncio.to_thread。
"""

from __future__ import annotations

import asyncio
import importlib
from typing import Any, Callable, TypeVar

from .base import ObjectInfo, ObjectStorageAdapter

_T = TypeVar("_T")


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（Azure Blob provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


class Adapter(ObjectStorageAdapter):
    """Azure Blob 适配器：BlobServiceClient → ContainerClient，懒初始化并缓存。"""

    _PROVIDER: str = "Azure Blob"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._container: Any = None

    # ------------------------------------------------------------- 内部工具
    def _get_container(self) -> Any:
        if self._container is None:
            azure_blob = _require("azure.storage.blob", "azure-storage-blob")
            s = self._settings
            endpoint = str(getattr(s, "OBJECT_STORAGE_ENDPOINT", "") or "")
            container_name = str(s.OBJECT_STORAGE_BUCKET)
            if "AccountKey=" in endpoint or endpoint.startswith(
                "DefaultEndpointsProtocol"
            ):
                service = azure_blob.BlobServiceClient.from_connection_string(endpoint)
            else:
                account_name = str(getattr(s, "OBJECT_STORAGE_ACCESS_KEY", "") or "")
                account_key = str(getattr(s, "OBJECT_STORAGE_SECRET_KEY", "") or "")
                credential: Any = None
                if account_name and account_key:
                    credential = {
                        "account_name": account_name,
                        "account_key": account_key,
                    }
                service = azure_blob.BlobServiceClient(
                    account_url=endpoint, credential=credential
                )
            self._container = service.get_container_client(container_name)
        return self._container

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
            azure_blob = _require("azure.storage.blob", "azure-storage-blob")
            container = self._get_container()
            content_settings = None
            if content_type:
                content_settings = azure_blob.ContentSettings(
                    content_type=content_type
                )
            container.upload_blob(
                name=key,
                data=data,
                overwrite=True,
                content_settings=content_settings,
            )

        await self._run(_do, f"put_object({key})")

    async def get_object(self, key: str) -> bytes:
        def _do() -> bytes:
            container = self._get_container()
            return container.download_blob(key).readall()

        return await self._run(_do, f"get_object({key})")

    async def delete_object(self, key: str) -> None:
        def _do() -> None:
            container = self._get_container()
            container.delete_blob(key)

        await self._run(_do, f"delete_object({key})")

    async def object_exists(self, key: str) -> bool:
        def _do() -> bool:
            container = self._get_container()
            return bool(container.get_blob_client(key).exists())

        return await self._run(_do, f"object_exists({key})")

    async def list_objects(self, prefix: str = "") -> list[ObjectInfo]:
        def _do() -> list[ObjectInfo]:
            container = self._get_container()
            out: list[ObjectInfo] = []
            for blob in container.list_blobs(name_starts_with=prefix):
                out.append(
                    ObjectInfo(
                        key=str(blob.name),
                        size=int(blob.size or 0),
                        last_modified=blob.last_modified,
                    )
                )
            return out

        return await self._run(_do, f"list_objects(prefix={prefix!r})")

    async def health_check(self) -> None:
        def _do() -> None:
            container = self._get_container()
            container.get_container_properties()

        await self._run(_do, "health_check")
