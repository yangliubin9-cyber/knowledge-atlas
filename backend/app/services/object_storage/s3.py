"""Amazon S3 对象存储适配器（provider: s3）。

档位     : A 档
SDK      : boto3（pip install boto3；核心依赖已包含，此处仍按统一懒加载写法处理）
配置字段 : OBJECT_STORAGE_BUCKET / OBJECT_STORAGE_ENDPOINT（可空，空则走 AWS 官方端点，
           非空可对接任意 S3 兼容服务）/ OBJECT_STORAGE_ACCESS_KEY /
           OBJECT_STORAGE_SECRET_KEY / OBJECT_STORAGE_REGION
已知限制 :
- boto3 为同步 SDK，所有调用统一包 asyncio.to_thread。
- ACCESS_KEY 为空时走 boto3 默认凭证链（环境变量 / IAM Role / ~/.aws）。
"""

from __future__ import annotations

from functools import partial
from typing import Any

from app.services._sdk import SyncSDKMixin, require

from .base import ObjectInfo, ObjectStorageAdapter

_require = partial(require, provider="S3")


class Adapter(SyncSDKMixin, ObjectStorageAdapter):
    """S3 适配器：boto3 client，懒初始化并缓存。

    构造注入（local 适配器 minio 模式委托本类时使用）：
    - endpoint / region：覆盖 settings 对应字段（None = 用 settings）。
    - path_style：True 时强制 path-style 寻址（MinIO 等 S3 兼容服务需要）。
    """

    _PROVIDER: str = "S3"

    def __init__(
        self,
        settings: Any,
        *,
        endpoint: str | None = None,
        region: str | None = None,
        path_style: bool = False,
    ) -> None:
        self._settings = settings
        self._endpoint_override = endpoint
        self._region_override = region
        self._path_style = path_style
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    @property
    def _bucket(self) -> str:
        return str(self._settings.OBJECT_STORAGE_BUCKET)

    def _get_client(self) -> Any:
        if self._client is None:
            boto3 = _require("boto3", "boto3")
            s = self._settings
            kwargs: dict[str, Any] = {}
            region = self._region_override or str(getattr(s, "OBJECT_STORAGE_REGION", "") or "")
            endpoint = self._endpoint_override or str(getattr(s, "OBJECT_STORAGE_ENDPOINT", "") or "")
            access_key = str(getattr(s, "OBJECT_STORAGE_ACCESS_KEY", "") or "")
            secret_key = str(getattr(s, "OBJECT_STORAGE_SECRET_KEY", "") or "")
            if region:
                kwargs["region_name"] = region
            if endpoint:
                kwargs["endpoint_url"] = endpoint
            if access_key:
                kwargs["aws_access_key_id"] = access_key
                kwargs["aws_secret_access_key"] = secret_key
            if self._path_style:
                botocore_config = _require("botocore.config", "boto3")
                kwargs["config"] = botocore_config.Config(
                    s3={"addressing_style": "path"}, connect_timeout=5, read_timeout=30
                )
            self._client = boto3.client("s3", **kwargs)
        return self._client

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
            return resp["Body"].read()

        return await self._run(_do, f"get_object({key})")

    async def delete_object(self, key: str) -> None:
        def _do() -> None:
            client = self._get_client()
            client.delete_object(Bucket=self._bucket, Key=key)

        await self._run(_do, f"delete_object({key})")

    async def object_exists(self, key: str) -> bool:
        def _do() -> bool:
            client = self._get_client()
            exceptions = _require("botocore.exceptions", "boto3")
            try:
                client.head_object(Bucket=self._bucket, Key=key)
                return True
            except exceptions.ClientError as exc:
                error = exc.response.get("Error", {})
                status = exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
                if status == 404 or error.get("Code") in {"404", "NoSuchKey", "NotFound"}:
                    return False
                raise

        return await self._run(_do, f"object_exists({key})")

    async def list_objects(self, prefix: str = "") -> list[ObjectInfo]:
        def _do() -> list[ObjectInfo]:
            client = self._get_client()
            out: list[ObjectInfo] = []
            paginator = client.get_paginator("list_objects_v2")
            for page in paginator.paginate(Bucket=self._bucket, Prefix=prefix):
                for item in page.get("Contents", []):
                    out.append(
                        ObjectInfo(
                            key=str(item["Key"]),
                            size=int(item["Size"]),
                            last_modified=item["LastModified"],
                        )
                    )
            return out

        return await self._run(_do, f"list_objects(prefix={prefix!r})")

    async def health_check(self) -> None:
        def _do() -> None:
            client = self._get_client()
            client.head_bucket(Bucket=self._bucket)

        await self._run(_do, "health_check")
