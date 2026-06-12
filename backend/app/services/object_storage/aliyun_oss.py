"""阿里云 OSS 对象存储适配器（provider: aliyun-oss）。

档位     : B 档 —— 未经真实实例验证，交付前需在客户环境实测。
SDK      : oss2（pip install oss2）
配置字段 : OBJECT_STORAGE_BUCKET / OBJECT_STORAGE_ENDPOINT（形如
           https://oss-cn-hangzhou.aliyuncs.com）/ OBJECT_STORAGE_ACCESS_KEY /
           OBJECT_STORAGE_SECRET_KEY / OBJECT_STORAGE_REGION（未直接使用，
           区域信息已含在 ENDPOINT 中）
已知限制 :
- oss2 为同步 SDK，所有调用统一包 asyncio.to_thread。
- ObjectIterator 的 last_modified 为 Unix 时间戳（秒），统一转为 UTC datetime。
"""

from __future__ import annotations

import asyncio
import importlib
from datetime import datetime, timezone
from typing import Any, Callable, TypeVar

from .base import ObjectInfo, ObjectStorageAdapter

_T = TypeVar("_T")


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（阿里云 OSS provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


class Adapter(ObjectStorageAdapter):
    """阿里云 OSS 适配器：oss2.Bucket，懒初始化并缓存。"""

    _PROVIDER: str = "阿里云 OSS"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._bucket: Any = None

    # ------------------------------------------------------------- 内部工具
    def _get_bucket(self) -> Any:
        if self._bucket is None:
            oss2 = _require("oss2", "oss2")
            s = self._settings
            auth = oss2.Auth(
                str(s.OBJECT_STORAGE_ACCESS_KEY),
                str(s.OBJECT_STORAGE_SECRET_KEY),
            )
            self._bucket = oss2.Bucket(
                auth,
                str(s.OBJECT_STORAGE_ENDPOINT),
                str(s.OBJECT_STORAGE_BUCKET),
            )
        return self._bucket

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
            bucket = self._get_bucket()
            headers = {"Content-Type": content_type} if content_type else None
            bucket.put_object(key, data, headers=headers)

        await self._run(_do, f"put_object({key})")

    async def get_object(self, key: str) -> bytes:
        def _do() -> bytes:
            bucket = self._get_bucket()
            return bucket.get_object(key).read()

        return await self._run(_do, f"get_object({key})")

    async def delete_object(self, key: str) -> None:
        def _do() -> None:
            bucket = self._get_bucket()
            bucket.delete_object(key)

        await self._run(_do, f"delete_object({key})")

    async def object_exists(self, key: str) -> bool:
        def _do() -> bool:
            bucket = self._get_bucket()
            return bool(bucket.object_exists(key))

        return await self._run(_do, f"object_exists({key})")

    async def list_objects(self, prefix: str = "") -> list[ObjectInfo]:
        def _do() -> list[ObjectInfo]:
            oss2 = _require("oss2", "oss2")
            bucket = self._get_bucket()
            out: list[ObjectInfo] = []
            for obj in oss2.ObjectIterator(bucket, prefix=prefix):
                out.append(
                    ObjectInfo(
                        key=str(obj.key),
                        size=int(obj.size or 0),
                        last_modified=datetime.fromtimestamp(
                            float(obj.last_modified), tz=timezone.utc
                        ),
                    )
                )
            return out

        return await self._run(_do, f"list_objects(prefix={prefix!r})")

    async def health_check(self) -> None:
        def _do() -> None:
            bucket = self._get_bucket()
            bucket.get_bucket_info()

        await self._run(_do, "health_check")
