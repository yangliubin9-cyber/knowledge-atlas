"""Milvus 向量数据库适配器（provider: milvus）。

档位     : A 档
SDK      : pymilvus >= 2.4（pip install pymilvus，使用 MilvusClient 接口）
配置字段 : VECTOR_DB_HOST / VECTOR_DB_PORT / VECTOR_DB_API_KEY（作 token，可空）/
           EMBEDDING_DIM / VECTOR_DISTANCE_METRIC
存储约定 : 快速建表模式——主键字段 id（string）、向量字段 vector，payload 字段
           走 dynamic field（enable_dynamic_field=True）。
filter   : {字段: 精确匹配值} 翻译为 Milvus 布尔表达式 `k == "v" and ...`。
已知限制 :
- score 即 Milvus 返回的 distance（COSINE/IP 越大越相似，L2 越小越相似）。
- id 最大长度 512 字符（建表时 max_length=512）。
- 同步 SDK，所有调用统一包 asyncio.to_thread。
"""

from __future__ import annotations

import asyncio
import importlib
import json
from typing import Any, Callable, TypeVar

from .base import SearchHit, VectorDBAdapter, VectorPoint

_T = TypeVar("_T")


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（Milvus provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


def _filter_expr(filter: dict | None) -> str:
    """把 {payload字段: 精确匹配值} 翻译为 Milvus 布尔表达式。"""
    if not filter:
        return ""
    parts: list[str] = []
    for key, value in filter.items():
        if isinstance(value, bool):
            parts.append(f"{key} == {str(value).lower()}")
        elif isinstance(value, (int, float)):
            parts.append(f"{key} == {value}")
        else:
            parts.append(f"{key} == {json.dumps(str(value), ensure_ascii=False)}")
    return " and ".join(parts)


class Adapter(VectorDBAdapter):
    """Milvus 适配器：MilvusClient，懒初始化并缓存。"""

    _PROVIDER: str = "Milvus"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    def _get_client(self) -> Any:
        if self._client is None:
            pymilvus = _require("pymilvus", "pymilvus")
            s = self._settings
            uri = f"http://{s.VECTOR_DB_HOST}:{s.VECTOR_DB_PORT}"
            token = str(getattr(s, "VECTOR_DB_API_KEY", "") or "")
            self._client = pymilvus.MilvusClient(uri=uri, token=token)
        return self._client

    @staticmethod
    def _metric_type(metric: str) -> str:
        metric_map = {
            "cosine": "COSINE",
            "l2": "L2",
            "euclid": "L2",
            "euclidean": "L2",
            "ip": "IP",
            "dot": "IP",
        }
        return metric_map.get(metric.lower(), "COSINE")

    async def _run(self, fn: Callable[[], _T], op: str) -> _T:
        try:
            return await asyncio.to_thread(fn)
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(f"{self._PROVIDER} {op} 失败：{exc}") from exc

    # ------------------------------------------------------------- 接口实现
    async def ensure_collection(self, name: str, dim: int, metric: str) -> None:
        def _do() -> None:
            client = self._get_client()
            if client.has_collection(name):
                return
            client.create_collection(
                collection_name=name,
                dimension=int(dim),
                metric_type=self._metric_type(metric),
                primary_field_name="id",
                id_type="string",
                max_length=512,
                vector_field_name="vector",
                auto_id=False,
                enable_dynamic_field=True,
            )

        await self._run(_do, f"ensure_collection({name})")

    async def upsert(self, collection: str, points: list[VectorPoint]) -> None:
        def _do() -> None:
            client = self._get_client()
            rows = [
                {"id": point.id, "vector": point.vector, **point.payload}
                for point in points
            ]
            client.upsert(collection_name=collection, data=rows)

        await self._run(_do, f"upsert({collection}, {len(points)} points)")

    async def search(
        self,
        collection: str,
        vector: list[float],
        top_k: int,
        filter: dict | None = None,
    ) -> list[SearchHit]:
        def _do() -> list[SearchHit]:
            client = self._get_client()
            result = client.search(
                collection_name=collection,
                data=[vector],
                limit=top_k,
                filter=_filter_expr(filter),
                output_fields=["*"],
            )
            hits: list[SearchHit] = []
            for item in (result[0] if result else []):
                entity = dict(item.get("entity") or {})
                entity.pop("vector", None)
                hit_id = str(item.get("id", entity.get("id", "")))
                entity.pop("id", None)
                hits.append(
                    SearchHit(
                        id=hit_id,
                        score=float(item.get("distance", 0.0)),
                        payload=entity,
                    )
                )
            return hits

        return await self._run(_do, f"search({collection}, top_k={top_k})")

    async def delete(self, collection: str, ids: list[str]) -> None:
        def _do() -> None:
            client = self._get_client()
            client.delete(collection_name=collection, ids=ids)

        await self._run(_do, f"delete({collection}, {len(ids)} ids)")

    async def count(self, collection: str) -> int:
        def _do() -> int:
            client = self._get_client()
            result = client.query(
                collection_name=collection,
                filter="",
                output_fields=["count(*)"],
            )
            if not result:
                return 0
            return int(result[0].get("count(*)", 0))

        return await self._run(_do, f"count({collection})")

    async def drop_collection(self, name: str) -> None:
        def _do() -> None:
            client = self._get_client()
            client.drop_collection(collection_name=name)

        await self._run(_do, f"drop_collection({name})")

    async def health_check(self) -> None:
        def _do() -> None:
            client = self._get_client()
            client.list_collections()

        await self._run(_do, "health_check")
