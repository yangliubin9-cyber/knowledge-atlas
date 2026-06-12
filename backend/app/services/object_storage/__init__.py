"""Object Storage provider 工厂：按 OBJECT_STORAGE_PROVIDER 用 importlib 懒加载。

local（filesystem/minio 双模）由本项目实现；s3 / azure-blob / aliyun-oss /
google-storage / tencent-cos / volcengine-tos / huawei-obs 由并行适配器补齐。
"""
from __future__ import annotations

from app.services import load_adapter
from app.services.object_storage.base import ObjectInfo, ObjectStorageAdapter


def get_object_storage_adapter(settings) -> ObjectStorageAdapter:
    return load_adapter("object_storage", settings.OBJECT_STORAGE_PROVIDER, "OBJECT_STORAGE_PROVIDER")(settings)


__all__ = ["ObjectStorageAdapter", "ObjectInfo", "get_object_storage_adapter"]
