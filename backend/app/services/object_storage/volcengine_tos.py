"""火山引擎 TOS 对象存储适配器（provider: volcengine-tos）。

档位     : B 档 —— 未经真实实例验证，交付前需在客户环境实测。
SDK      : tos（pip install tos，火山引擎官方 Python SDK）
配置字段 : OBJECT_STORAGE_BUCKET / OBJECT_STORAGE_ENDPOINT（形如
           tos-cn-beijing.volces.com）/ OBJECT_STORAGE_ACCESS_KEY /
           OBJECT_STORAGE_SECRET_KEY / OBJECT_STORAGE_REGION（形如 cn-beijing）
已知限制 :
- 同步 SDK，所有调用统一包 asyncio.to_thread。
- object_exists 通过 head_object + 404 判断（依赖 tos.exceptions.TosServerError）。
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
            f"缺少 Python 包 '{module}'（火山引擎 TOS provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


class Adapter(ObjectStorageAdapter):
    """火山引擎 TOS 适配器：TosClientV2，懒初始化并缓存。"""

    _PROVIDER: str = "火山引擎 TOS"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    @property
    def _bucket(self) -> str:
        return str(self._settings.OBJECT_STORAGE_BUCKET)

    def _get_client(self) -> Any:
        if self._client is None:
            tos = _require("tos", "tos")
            s = self._settings
            self._client = tos.TosClientV2(
                ak=str(s.OBJECT_STORAGE_ACCESS_KEY),
                sk=str(s.OBJECT_STORAGE_SECRET_KEY),
                endpoint=str(s.OBJECT_STORAGE_ENDPOINT),
                region=str(getattr(s, "OBJECT_STORAGE_REGION", "") or ""),
            )
        return self._client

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
            client = self._get_client()
            kwargs: dict[str, Any] = {"content": data}
            if content_type:
                kwargs["content_type"] = content_type
            client.put_object(self._bucket, key, **kwargs)

        await self._run(_do, f"put_object({key})")

    async def get_object(self, key: str) -> bytes:
        def _do() -> bytes:
            client = self._get_client()
            resp = client.get_object(self._bucket, key)
            return resp.read()

        return await self._run(_do, f"get_object({key})")

    async def delete_object(self, key: str) -> None:
        def _do() -> None:
            client = self._get_client()
            client.delete_object(self._bucket, key)

        await self._run(_do, f"delete_object({key})")

    async def object_exists(self, key: str) -> bool:
        def _do() -> bool:
            client = self._get_client()
            exceptions = _require("tos.exceptions", "tos")
            try:
                client.head_object(self._bucket, key)
                return True
            except exceptions.TosServerError as exc:
                if getattr(exc, "status_code", None) == 404:
                    return False
                raise

        return await self._run(_do, f"object_exists({key})")

    async def list_objects(self, prefix: str = "") -> list[ObjectInfo]:
        def _do() -> list[ObjectInfo]:
            client = self._get_client()
            out: list[ObjectInfo] = []
            token: str | None = None
            while True:
                kwargs: dict[str, Any] = {"prefix": prefix, "max_keys": 1000}
                if token:
                    kwargs["continuation_token"] = token
                resp = client.list_objects_type2(self._bucket, **kwargs)
                for item in resp.contents or []:
                    out.append(
                        ObjectInfo(
                            key=str(item.key),
                            size=int(item.size or 0),
                            last_modified=item.last_modified,
                        )
                    )
                if getattr(resp, "is_truncated", False):
                    token = getattr(resp, "next_continuation_token", None)
                    if not token:
                        break
                else:
                    break
            return out

        return await self._run(_do, f"list_objects(prefix={prefix!r})")

    async def health_check(self) -> None:
        def _do() -> None:
            client = self._get_client()
            client.head_bucket(self._bucket)

        await self._run(_do, "health_check")
