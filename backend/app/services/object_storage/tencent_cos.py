"""腾讯云 COS 对象存储适配器（provider: tencent-cos）。

档位     : B 档 —— 未经真实实例验证，交付前需在客户环境实测。
SDK      : cos-python-sdk-v5（pip install cos-python-sdk-v5，import 名为 qcloud_cos）
配置字段 : OBJECT_STORAGE_BUCKET（形如 examplebucket-1250000000，须带 APPID 后缀）/
           OBJECT_STORAGE_ENDPOINT（可空，自定义域名/内网端点时填）/
           OBJECT_STORAGE_ACCESS_KEY（SecretId）/ OBJECT_STORAGE_SECRET_KEY（SecretKey）/
           OBJECT_STORAGE_REGION（形如 ap-guangzhou）
已知限制 :
- 同步 SDK，所有调用统一包 asyncio.to_thread。
- list_objects 的 LastModified 为 ISO8601 字符串，统一解析为 datetime。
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
            f"缺少 Python 包 '{module}'（腾讯云 COS provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


def _parse_datetime(value: Any) -> datetime:
    """COS 返回的时间戳可能是 datetime / ISO8601 字符串，做统一解析。"""
    if isinstance(value, datetime):
        return value
    text = str(value).strip()
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S.%fZ", "%a, %d %b %Y %H:%M:%S %Z"):
        try:
            return datetime.strptime(text, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    raise RuntimeError(f"腾讯云 COS 返回了无法解析的时间戳：{value!r}")


class Adapter(ObjectStorageAdapter):
    """腾讯云 COS 适配器：CosS3Client，懒初始化并缓存。"""

    _PROVIDER: str = "腾讯云 COS"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    @property
    def _bucket(self) -> str:
        return str(self._settings.OBJECT_STORAGE_BUCKET)

    def _get_client(self) -> Any:
        if self._client is None:
            qcloud_cos = _require("qcloud_cos", "cos-python-sdk-v5")
            s = self._settings
            endpoint = str(getattr(s, "OBJECT_STORAGE_ENDPOINT", "") or "")
            config = qcloud_cos.CosConfig(
                Region=str(getattr(s, "OBJECT_STORAGE_REGION", "") or "") or None,
                SecretId=str(s.OBJECT_STORAGE_ACCESS_KEY),
                SecretKey=str(s.OBJECT_STORAGE_SECRET_KEY),
                Endpoint=endpoint or None,
            )
            self._client = qcloud_cos.CosS3Client(config)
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
            extra: dict[str, Any] = {}
            if content_type:
                extra["ContentType"] = content_type
            client.put_object(Bucket=self._bucket, Key=key, Body=data, **extra)

        await self._run(_do, f"put_object({key})")

    async def get_object(self, key: str) -> bytes:
        def _do() -> bytes:
            client = self._get_client()
            resp = client.get_object(Bucket=self._bucket, Key=key)
            return resp["Body"].get_raw_stream().read()

        return await self._run(_do, f"get_object({key})")

    async def delete_object(self, key: str) -> None:
        def _do() -> None:
            client = self._get_client()
            client.delete_object(Bucket=self._bucket, Key=key)

        await self._run(_do, f"delete_object({key})")

    async def object_exists(self, key: str) -> bool:
        def _do() -> bool:
            client = self._get_client()
            return bool(client.object_exists(Bucket=self._bucket, Key=key))

        return await self._run(_do, f"object_exists({key})")

    async def list_objects(self, prefix: str = "") -> list[ObjectInfo]:
        def _do() -> list[ObjectInfo]:
            client = self._get_client()
            out: list[ObjectInfo] = []
            marker = ""
            while True:
                resp = client.list_objects(
                    Bucket=self._bucket, Prefix=prefix, Marker=marker, MaxKeys=1000
                )
                for item in resp.get("Contents", []):
                    out.append(
                        ObjectInfo(
                            key=str(item["Key"]),
                            size=int(item["Size"]),
                            last_modified=_parse_datetime(item["LastModified"]),
                        )
                    )
                if str(resp.get("IsTruncated", "false")).lower() == "true":
                    marker = str(resp.get("NextMarker", ""))
                    if not marker:
                        break
                else:
                    break
            return out

        return await self._run(_do, f"list_objects(prefix={prefix!r})")

    async def health_check(self) -> None:
        def _do() -> None:
            client = self._get_client()
            client.head_bucket(Bucket=self._bucket)

        await self._run(_do, "health_check")
