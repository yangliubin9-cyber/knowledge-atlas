"""OpenSearch 向量数据库适配器（provider: opensearch）。

档位     : A 档
SDK      : opensearch-py（pip install opensearch-py）
配置字段 : VECTOR_DB_HOST / VECTOR_DB_PORT / VECTOR_DB_API_KEY（作 basic auth 密码，
           用户名 getattr(settings, 'VECTOR_DB_USER', 'admin')；为空则匿名）/
           EMBEDDING_DIM / VECTOR_DISTANCE_METRIC
索引约定 : collection 名转小写并替换非法字符为 '_'（OpenSearch 索引名要求小写）；
           向量字段 embedding（knn_vector + hnsw），payload 存于 payload 对象字段，
           其字符串子字段通过 dynamic_templates 映射为 keyword 以支持 term 精确过滤。
filter   : {字段: 值} 翻译为 bool.filter 下的 term 查询（payload.<字段>）。
已知限制 :
- score 即 OpenSearch _score（已按 space_type 归一，越大越相似）。
- knn 子句放在 bool.must 内，filter 为后过滤语义，极端情况下返回数可能少于 top_k。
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
            f"缺少 Python 包 '{module}'（OpenSearch 协议 provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


class Adapter(VectorDBAdapter):
    """OpenSearch 适配器：knn_vector 索引 + bool/term 过滤。"""

    _PROVIDER: str = "OpenSearch"
    # 子类（如 Lindorm）可覆写以调整默认值
    _DEFAULT_USER: str = "admin"
    _USE_SSL: bool = False

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    @staticmethod
    def _index_name(name: str) -> str:
        return _INDEX_SANITIZE_RE.sub("_", name.lower())

    @staticmethod
    def _space_type(metric: str) -> str:
        metric_map = {
            "cosine": "cosinesimil",
            "l2": "l2",
            "euclid": "l2",
            "euclidean": "l2",
            "ip": "innerproduct",
            "dot": "innerproduct",
        }
        return metric_map.get(metric.lower(), "cosinesimil")

    def _get_client(self) -> Any:
        if self._client is None:
            opensearchpy = _require("opensearchpy", "opensearch-py")
            s = self._settings
            password = str(getattr(s, "VECTOR_DB_API_KEY", "") or "")
            user = str(getattr(s, "VECTOR_DB_USER", self._DEFAULT_USER))
            http_auth = (user, password) if password else None
            self._client = opensearchpy.OpenSearch(
                hosts=[{"host": str(s.VECTOR_DB_HOST), "port": int(s.VECTOR_DB_PORT)}],
                http_auth=http_auth,
                use_ssl=self._USE_SSL,
                verify_certs=False,
                timeout=30,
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
            body = {
                "settings": {"index": {"knn": True}},
                "mappings": {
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
                            "type": "knn_vector",
                            "dimension": int(dim),
                            "method": {
                                "name": "hnsw",
                                "space_type": self._space_type(metric),
                            },
                        },
                        "payload": {"type": "object", "dynamic": True},
                    },
                },
            }
            client.indices.create(index=index, body=body)

        await self._run(_do, f"ensure_collection({name})")

    async def upsert(self, collection: str, points: list[VectorPoint]) -> None:
        def _do() -> None:
            client = self._get_client()
            index = self._index_name(collection)
            actions: list[dict[str, Any]] = []
            for point in points:
                actions.append({"index": {"_index": index, "_id": point.id}})
                actions.append({"embedding": point.vector, "payload": point.payload})
            resp = client.bulk(body=actions, refresh=True)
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
            knn_clause: dict[str, Any] = {
                "knn": {"embedding": {"vector": vector, "k": top_k}}
            }
            if filter:
                query: dict[str, Any] = {
                    "bool": {
                        "must": [knn_clause],
                        "filter": [
                            {"term": {f"payload.{key}": value}}
                            for key, value in filter.items()
                        ],
                    }
                }
            else:
                query = knn_clause
            resp = client.search(index=index, body={"size": top_k, "query": query})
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
            actions = [
                {"delete": {"_index": index, "_id": doc_id}} for doc_id in ids
            ]
            client.bulk(body=actions, refresh=True)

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
                raise RuntimeError(f"{self._PROVIDER} ping 失败（节点不可达或认证失败）")

        await self._run(_do, "health_check")
