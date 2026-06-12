"""Object Storage provider 工厂：按 OBJECT_STORAGE_PROVIDER 用 importlib 懒加载。

provider 名中的 `-` 转 `_`（如 azure-blob -> azure_blob）。
local（filesystem/minio 双模）由本项目实现；s3 / azure-blob / aliyun-oss /
google-storage / tencent-cos / volcengine-tos / huawei-obs 由并行适配器补齐（PENDING）。
"""
from __future__ import annotations

import importlib

from app.services.object_storage.base import ObjectInfo, ObjectStorageAdapter


def get_object_storage_adapter(settings) -> ObjectStorageAdapter:
    provider = settings.OBJECT_STORAGE_PROVIDER.strip().lower()
    module_name = f"app.services.object_storage.{provider.replace('-', '_')}"
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        raise ValueError(f"unsupported OBJECT_STORAGE_PROVIDER: {provider!r} ({exc})") from exc
    adapter_cls = getattr(module, "Adapter", None)
    if adapter_cls is None:
        raise ValueError(f"object storage provider module {module_name} has no `Adapter` class")
    return adapter_cls(settings)


__all__ = ["ObjectStorageAdapter", "ObjectInfo", "get_object_storage_adapter"]
