"""华为云 OBS 对象存储适配器（provider: huawei-obs）。

档位     : B 档 —— 未经真实实例验证，交付前需在客户环境实测。
SDK      : esdk-obs-python（pip install esdk-obs-python，import 名为 obs）
配置字段 : OBJECT_STORAGE_BUCKET / OBJECT_STORAGE_ENDPOINT（形如
           https://obs.cn-north-4.myhuaweicloud.com）/ OBJECT_STORAGE_ACCESS_KEY /
           OBJECT_STORAGE_SECRET_KEY / OBJECT_STORAGE_REGION（未直接使用，
           区域信息已含在 ENDPOINT 中）
已知限制 :
- 同步 SDK，所有调用统一包 asyncio.to_thread。
- OBS SDK 不抛业务异常而是返回 resp.status，本适配器统一检查并转 RuntimeError。
- lastModified 字符串格式随 SDK 版本可能为 ISO8601 或 "YYYY/MM/DD HH:MM:SS"，
  已做兼容解析。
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
            f"缺少 Python 包 '{module}'（华为云 OBS provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


def _parse_datetime(value: Any) -> datetime:
    """兼容解析 OBS 返回的多种时间戳格式。"""
    if isinstance(value, datetime):
        return value
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(float(value), tz=timezone.utc)
    text = str(value).strip()
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        pass
    for fmt in ("%Y/%m/%d %H:%M:%S", "%a, %d %b %Y %H:%M:%S %Z"):
        try:
            return datetime.strptime(text, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    raise RuntimeError(f"华为云 OBS 返回了无法解析的时间戳：{value!r}")


class Adapter(ObjectStorageAdapter):
    """华为云 OBS 适配器：ObsClient，懒初始化并缓存。"""

    _PROVIDER: str = "华为云 OBS"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    @property
    def _bucket(self) -> str:
        return str(self._settings.OBJECT_STORAGE_BUCKET)

    def _get_client(self) -> Any:
        if self._client is None:
            obs = _require("obs", "esdk-obs-python")
            s = self._settings
            self._client = obs.ObsClient(
                access_key_id=str(s.OBJECT_STORAGE_ACCESS_KEY),
                secret_access_key=str(s.OBJECT_STORAGE_SECRET_KEY),
                server=str(s.OBJECT_STORAGE_ENDPOINT),
            )
        return self._client

    def _check_resp(self, resp: Any, op: str) -> None:
        status = int(getattr(resp, "status", 0) or 0)
        if status >= 300:
            raise RuntimeError(
                f"{self._PROVIDER} {op} 失败：status={status} "
                f"code={getattr(resp, 'errorCode', None)} "
                f"message={getattr(resp, 'errorMessage', None)}"
            )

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
            obs = _require("obs", "esdk-obs-python")
            client = self._get_client()
            headers = None
            if content_type:
                headers = obs.PutObjectHeader(contentType=content_type)
            resp = client.putContent(self._bucket, key, content=data, headers=headers)
            self._check_resp(resp, f"put_object({key})")

        await self._run(_do, f"put_object({key})")

    async def get_object(self, key: str) -> bytes:
        def _do() -> bytes:
            client = self._get_client()
            resp = client.getObject(self._bucket, key, loadStreamInMemory=True)
            self._check_resp(resp, f"get_object({key})")
            return bytes(resp.body.buffer)

        return await self._run(_do, f"get_object({key})")

    async def delete_object(self, key: str) -> None:
        def _do() -> None:
            client = self._get_client()
            resp = client.deleteObject(self._bucket, key)
            self._check_resp(resp, f"delete_object({key})")

        await self._run(_do, f"delete_object({key})")

    async def object_exists(self, key: str) -> bool:
        def _do() -> bool:
            client = self._get_client()
            resp = client.getObjectMetadata(self._bucket, key)
            status = int(getattr(resp, "status", 0) or 0)
            if status < 300:
                return True
            if status == 404:
                return False
            self._check_resp(resp, f"object_exists({key})")
            return False  # 不可达，仅满足类型检查

        return await self._run(_do, f"object_exists({key})")

    async def list_objects(self, prefix: str = "") -> list[ObjectInfo]:
        def _do() -> list[ObjectInfo]:
            client = self._get_client()
            out: list[ObjectInfo] = []
            marker: str | None = None
            while True:
                resp = client.listObjects(
                    self._bucket, prefix=prefix, marker=marker, max_keys=1000
                )
                self._check_resp(resp, f"list_objects(prefix={prefix!r})")
                body = resp.body
                for item in getattr(body, "contents", None) or []:
                    out.append(
                        ObjectInfo(
                            key=str(item.key),
                            size=int(item.size or 0),
                            last_modified=_parse_datetime(item.lastModified),
                        )
                    )
                if getattr(body, "is_truncated", False):
                    marker = getattr(body, "next_marker", None)
                    if not marker:
                        break
                else:
                    break
            return out

        return await self._run(_do, f"list_objects(prefix={prefix!r})")

    async def health_check(self) -> None:
        def _do() -> None:
            client = self._get_client()
            resp = client.headBucket(self._bucket)
            self._check_resp(resp, "health_check")

        await self._run(_do, "health_check")
