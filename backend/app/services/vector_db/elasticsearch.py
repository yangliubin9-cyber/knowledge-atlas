"""Elasticsearch 8.x 向量数据库适配器（provider: elasticsearch）。

档位     : A 档
SDK      : elasticsearch >= 8, < 9（pip install "elasticsearch>=8,<9"）
配置字段 : VECTOR_DB_HOST / VECTOR_DB_PORT / VECTOR_DB_API_KEY（作 ES api_key，
           可空；如需 basic auth 由部署侧改用 API key 方案）/
           EMBEDDING_DIM / VECTOR_DISTANCE_METRIC
索引约定 : collection 名转小写并替换非法字符为 '_'；向量字段 embedding
           （dense_vector, index=True）+ knn 检索；payload 存于 payload 对象字段，
           其字符串子字段通过 dynamic_templates 映射为 keyword 以支持 term 精确过滤。
filter   : {字段: 值} 翻译为 knn.filter 下的 term 查询（payload.<字段>）。
已知限制 :
- dot_product 相似度要求向量已归一化（ES 8 限制），否则请用 cosine。
- score 即 ES _score（按 similarity 归一，越大越相似）。
- 同步 SDK，所有调用统一包 asyncio.to_thread。
"""

from __future__ import annotations

import asyncio
import importlib
import re
from typing import Any, Callable, TypeVar

from .base import SearchHit, VectorDBAdapter, VectorPoint

_T = TypeVar("_T")

_INDEX_SANITIZE_RE = re.compile(r"[^a-z0-9_\-]")


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（Elasticsearch provider 需要）。"
            f'请安装：pip install "{pip_package}"'
        ) from exc


class Adapter(VectorDBAdapter):
    """Elasticsearch 8.x 适配器：dense_vector + knn 检索。"""

    _PROVIDER: str = "Elasticsearch"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    @staticmethod
    def _index_name(name: str) -> str:
        return _INDEX_SANITIZE_RE.sub("_", name.lower())

    @staticmethod
    def _similarity(metric: str) -> str:
        metric_map = {
            "cosine": "cosine",
            "l2": "l2_norm",
            "euclid": "l2_norm",
            "euclidean": "l2_norm",
            "ip": "dot_product",
            "dot": "dot_product",
        }
        return metric_map.get(metric.lower(), "cosine")

    def _get_client(self) -> Any:
        if self._client is None:
            elasticsearch = _require("elasticsearch", "elasticsearch>=8,<9")
            s = self._settings
            url = f"http://{s.VECTOR_DB_HOST}:{s.VECTOR_DB_PORT}"
            api_key = str(getattr(s, "VECTOR_DB_API_KEY", "") or "")
            self._client = elasticsearch.Elasticsearch(
                url,
                api_key=api_key or None,
                request_timeout=30,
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
    async def ensure_collection(self, name: str, dim: int, metric: str) -> None:
        def _do() -> None:
            client = self._get_client()
            index = self._index_name(name)
            if client.indices.exists(index=index):
                return
            mappings = {
                "dynamic_templates": [
                    {
                        "payload_strings_as_keyword": {
                            "path_match": "payload.*",
                            "match_mapping_type": "string",
                            "mapping": {"type": "keyword"},
                        }
                    }
                ],
                "properties": {
                    "embedding": {
                        "type": "dense_vector",
                        "dims": int(dim),
                        "index": True,
                        "similarity": self._similarity(metric),
                    },
                    "payload": {"type": "object", "dynamic": True},
                },
            }
            client.indices.create(index=index, mappings=mappings)

        await self._run(_do, f"ensure_collection({name})")

    async def upsert(self, collection: str, points: list[VectorPoint]) -> None:
        def _do() -> None:
            client = self._get_client()
            index = self._index_name(collection)
            operations: list[dict[str, Any]] = []
            for point in points:
                operations.append({"index": {"_index": index, "_id": point.id}})
                operations.append(
                    {"embedding": point.vector, "payload": point.payload}
                )
            resp = client.bulk(operations=operations, refresh=True)
            if resp.get("errors"):
                raise RuntimeError(
                    f"{self._PROVIDER} bulk upsert 存在失败项：{resp!r}"
                )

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
            index = self._index_name(collection)
            knn: dict[str, Any] = {
                "field": "embedding",
                "query_vector": vector,
                "k": top_k,
                "num_candidates": max(top_k * 4, 100),
            }
            if filter:
                knn["filter"] = [
                    {"term": {f"payload.{key}": value}}
                    for key, value in filter.items()
                ]
            resp = client.search(index=index, knn=knn, size=top_k)
            hits: list[SearchHit] = []
            for item in resp.get("hits", {}).get("hits", []):
                source = item.get("_source") or {}
                hits.append(
                    SearchHit(
                        id=str(item.get("_id", "")),
                        score=float(item.get("_score") or 0.0),
                        payload=dict(source.get("payload") or {}),
                    )
                )
            return hits

        return await self._run(_do, f"search({collection}, top_k={top_k})")

    async def delete(self, collection: str, ids: list[str]) -> None:
        def _do() -> None:
            client = self._get_client()
            index = self._index_name(collection)
            operations = [
                {"delete": {"_index": index, "_id": doc_id}} for doc_id in ids
            ]
            client.bulk(operations=operations, refresh=True)

        await self._run(_do, f"delete({collection}, {len(ids)} ids)")

    async def count(self, collection: str) -> int:
        def _do() -> int:
            client = self._get_client()
            index = self._index_name(collection)
            resp = client.count(index=index)
            return int(resp.get("count", 0))

        return await self._run(_do, f"count({collection})")

    async def drop_collection(self, name: str) -> None:
        def _do() -> None:
            client = self._get_client()
            index = self._index_name(name)
            if client.indices.exists(index=index):
                client.indices.delete(index=index)

        await self._run(_do, f"drop_collection({name})")

    async def health_check(self) -> None:
        def _do() -> None:
            client = self._get_client()
            if not client.ping():
                raise RuntimeError(
                    f"{self._PROVIDER} ping 失败（节点不可达或认证失败）"
                )

        await self._run(_do, "health_check")
