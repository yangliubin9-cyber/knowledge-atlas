"""腾讯云向量数据库适配器（provider: tencent，Tencent Cloud VectorDB）。

档位     : B 档 —— 未经真实实例验证（无腾讯云 VectorDB 实例），交付前需在客户环境实测。
SDK      : tcvectordb（pip install tcvectordb）
配置字段 : VECTOR_DB_HOST / VECTOR_DB_PORT / VECTOR_DB_API_KEY（账号 key）/
           VECTOR_DB_USER（settings 无此字段时兜底 'root'）/
           VECTOR_DB_NAME（作 database 名，settings 无此字段时兜底 'default_db'）/
           EMBEDDING_DIM / VECTOR_DISTANCE_METRIC
存储约定 : Document 主键 id + 向量字段 vector（HNSW 索引），payload 字段作为
           Document 顶层动态字段存储。
filter   : {字段: 值} 翻译为 tcvectordb Filter 表达式 `k="v" and ...`
           （非字符串值不加引号）。
已知限制 :
- count 依赖 describe_collection 返回的 document_count 元数据，可能有秒级延迟。
- payload 字段如需 filter，应在腾讯云控制台/建表时为对应字段配置 FilterIndex，
  本适配器默认只建主键与向量索引。
- 同步 SDK，所有调用统一包 asyncio.to_thread。
"""

from __future__ import annotations

import asyncio
import importlib
from typing import Any, Callable, TypeVar

from .base import SearchHit, VectorDBAdapter, VectorPoint

_T = TypeVar("_T")

_RESERVED_DOC_FIELDS = {"id", "vector", "score"}


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（腾讯云 VectorDB provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


def _filter_expr(filter: dict | None) -> str:
    """把 {字段: 精确匹配值} 翻译为 tcvectordb Filter 表达式字符串。"""
    if not filter:
        return ""
    parts: list[str] = []
    for key, value in filter.items():
        if isinstance(value, bool):
            parts.append(f"{key}={str(value).lower()}")
        elif isinstance(value, (int, float)):
            parts.append(f"{key}={value}")
        else:
            escaped = str(value).replace('"', '\\"')
            parts.append(f'{key}="{escaped}"')
    return " and ".join(parts)


class Adapter(VectorDBAdapter):
    """腾讯云 VectorDB 适配器：tcvectordb VectorDBClient，懒初始化并缓存。"""

    _PROVIDER: str = "腾讯云 VectorDB"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    def _get_client(self) -> Any:
        if self._client is None:
            tcvectordb = _require("tcvectordb", "tcvectordb")
            s = self._settings
            self._client = tcvectordb.VectorDBClient(
                url=f"http://{s.VECTOR_DB_HOST}:{s.VECTOR_DB_PORT}",
                username=str(getattr(s, "VECTOR_DB_USER", "root")),
                key=str(getattr(s, "VECTOR_DB_API_KEY", "") or ""),
                timeout=30,
            )
        return self._client

    @property
    def _database_name(self) -> str:
        return str(getattr(self._settings, "VECTOR_DB_NAME", "default_db"))

    def _get_database(self) -> Any:
        """获取（必要时创建）database 对象，兼容不同 SDK 版本的接口差异。"""
        client = self._get_client()
        db_name = self._database_name
        create_if_missing = getattr(client, "create_database_if_not_exists", None)
        if callable(create_if_missing):
            return create_if_missing(db_name)
        try:
            return client.database(db_name)
        except Exception:
            return client.create_database(db_name)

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
            enum_mod = _require("tcvectordb.model.enum", "tcvectordb")
            index_mod = _require("tcvectordb.model.index", "tcvectordb")
            database = self._get_database()
            existing = {
                getattr(coll, "collection_name", None)
                for coll in database.list_collections()
            }
            if name in existing:
                return
            metric_map = {
                "cosine": enum_mod.MetricType.COSINE,
                "l2": enum_mod.MetricType.L2,
                "euclid": enum_mod.MetricType.L2,
                "euclidean": enum_mod.MetricType.L2,
                "ip": enum_mod.MetricType.IP,
                "dot": enum_mod.MetricType.IP,
            }
            metric_type = metric_map.get(metric.lower(), enum_mod.MetricType.COSINE)
            index = index_mod.Index(
                index_mod.FilterIndex(
                    name="id",
                    field_type=enum_mod.FieldType.String,
                    index_type=enum_mod.IndexType.PRIMARY_KEY,
                ),
                index_mod.VectorIndex(
                    name="vector",
                    dimension=int(dim),
                    index_type=enum_mod.IndexType.HNSW,
                    metric_type=metric_type,
                    params=index_mod.HNSWParams(m=16, efconstruction=200),
                ),
            )
            database.create_collection(
                name=name,
                shard=1,
                replicas=0,
                description="managed by knowledge-atlas vector_db adapter",
                index=index,
            )

        await self._run(_do, f"ensure_collection({name})")

    async def upsert(self, collection: str, points: list[VectorPoint]) -> None:
        def _do() -> None:
            document_mod = _require("tcvectordb.model.document", "tcvectordb")
            coll = self._get_database().collection(collection)
            documents = [
                document_mod.Document(
                    id=point.id, vector=point.vector, **point.payload
                )
                for point in points
            ]
            coll.upsert(documents=documents)

        await self._run(_do, f"upsert({collection}, {len(points)} points)")

    async def search(
        self,
        collection: str,
        vector: list[float],
        top_k: int,
        filter: dict | None = None,
    ) -> list[SearchHit]:
        def _do() -> list[SearchHit]:
            document_mod = _require("tcvectordb.model.document", "tcvectordb")
            coll = self._get_database().collection(collection)
            filter_obj = None
            expr = _filter_expr(filter)
            if expr:
                filter_obj = document_mod.Filter(expr)
            result = coll.search(
                vectors=[vector],
                limit=top_k,
                filter=filter_obj,
                retrieve_vector=False,
            )
            hits: list[SearchHit] = []
            for item in (result[0] if result else []):
                doc = dict(item)
                hit_id = str(doc.get("id", ""))
                score = float(doc.get("score", 0.0))
                payload = {
                    key: value
                    for key, value in doc.items()
                    if key not in _RESERVED_DOC_FIELDS
                }
                hits.append(SearchHit(id=hit_id, score=score, payload=payload))
            return hits

        return await self._run(_do, f"search({collection}, top_k={top_k})")

    async def delete(self, collection: str, ids: list[str]) -> None:
        def _do() -> None:
            coll = self._get_database().collection(collection)
            coll.delete(document_ids=list(ids))

        await self._run(_do, f"delete({collection}, {len(ids)} ids)")

    async def count(self, collection: str) -> int:
        def _do() -> int:
            database = self._get_database()
            info = database.describe_collection(collection)
            doc_count = getattr(info, "document_count", None)
            if doc_count is None:
                raise RuntimeError(
                    f"{self._PROVIDER} describe_collection({collection}) "
                    f"未返回 document_count，无法统计数量"
                )
            return int(doc_count)

        return await self._run(_do, f"count({collection})")

    async def drop_collection(self, name: str) -> None:
        def _do() -> None:
            database = self._get_database()
            database.drop_collection(name)

        await self._run(_do, f"drop_collection({name})")

    async def health_check(self) -> None:
        def _do() -> None:
            client = self._get_client()
            client.list_databases()

        await self._run(_do, "health_check")
