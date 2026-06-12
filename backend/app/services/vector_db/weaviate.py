"""Weaviate 向量数据库适配器（provider: weaviate）。

档位     : A 档
SDK      : weaviate-client >= 4.x（pip install weaviate-client）
配置字段 : VECTOR_DB_HOST / VECTOR_DB_PORT（HTTP 端口）/ VECTOR_DB_API_KEY（可空）/
           EMBEDDING_DIM / VECTOR_DISTANCE_METRIC；
           gRPC 端口取 getattr(settings, 'VECTOR_DB_GRPC_PORT', 50051)
命名约定 : collection 对应 Weaviate class，首字母强制大写、'-' 替换为 '_'。
ID 约定  : Weaviate 仅接受 UUID 作为对象 id，因此用 uuid5(原始 id) 做确定性映射，
           原始 id 存于属性 orig_id；payload 其余字段经 auto-schema 直接作为对象属性。
已知限制 :
- payload 中如自带 orig_id 字段会被覆盖。
- dim 参数仅作记录（Weaviate 由首条向量决定维度）。
- score 语义：1 - distance（cosine 下即余弦相似度）。
- v4 client 为同步 SDK，所有调用统一包 asyncio.to_thread。
"""

from __future__ import annotations

import asyncio
import importlib
from typing import Any, Callable, TypeVar

from .base import SearchHit, VectorDBAdapter, VectorPoint

_T = TypeVar("_T")

_ORIG_ID_PROP = "orig_id"


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（Weaviate provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


class Adapter(VectorDBAdapter):
    """Weaviate v4 适配器：connect_to_custom，懒初始化并缓存。"""

    _PROVIDER: str = "Weaviate"

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._client: Any = None

    # ------------------------------------------------------------- 内部工具
    @staticmethod
    def _class_name(name: str) -> str:
        sanitized = name.replace("-", "_")
        return sanitized[:1].upper() + sanitized[1:]

    def _get_client(self) -> Any:
        if self._client is None:
            weaviate = _require("weaviate", "weaviate-client")
            s = self._settings
            api_key = str(getattr(s, "VECTOR_DB_API_KEY", "") or "")
            auth = weaviate.auth.AuthApiKey(api_key) if api_key else None
            host = str(s.VECTOR_DB_HOST)
            port = int(s.VECTOR_DB_PORT)
            grpc_port = int(getattr(s, "VECTOR_DB_GRPC_PORT", 50051))
            self._client = weaviate.connect_to_custom(
                http_host=host,
                http_port=port,
                http_secure=False,
                grpc_host=host,
                grpc_port=grpc_port,
                grpc_secure=False,
                auth_credentials=auth,
            )
        return self._client

    async def _run(self, fn: Callable[[], _T], op: str) -> _T:
        """同步 SDK 调用统一走线程池，并把 SDK 异常包装为 RuntimeError。"""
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
            wvc = _require("weaviate.classes.config", "weaviate-client")
            cls = self._class_name(name)
            if client.collections.exists(cls):
                return
            metric_map = {
                "cosine": wvc.VectorDistances.COSINE,
                "l2": wvc.VectorDistances.L2_SQUARED,
                "euclid": wvc.VectorDistances.L2_SQUARED,
                "euclidean": wvc.VectorDistances.L2_SQUARED,
                "dot": wvc.VectorDistances.DOT,
                "ip": wvc.VectorDistances.DOT,
            }
            distance = metric_map.get(metric.lower(), wvc.VectorDistances.COSINE)
            client.collections.create(
                name=cls,
                vectorizer_config=wvc.Configure.Vectorizer.none(),
                vector_index_config=wvc.Configure.VectorIndex.hnsw(
                    distance_metric=distance
                ),
            )

        await self._run(_do, f"ensure_collection({name})")

    async def upsert(self, collection: str, points: list[VectorPoint]) -> None:
        def _do() -> None:
            client = self._get_client()
            util = _require("weaviate.util", "weaviate-client")
            col = client.collections.get(self._class_name(collection))
            for point in points:
                uid = util.generate_uuid5(point.id)
                props = dict(point.payload)
                props[_ORIG_ID_PROP] = point.id
                if col.data.exists(uid):
                    col.data.replace(uuid=uid, properties=props, vector=point.vector)
                else:
                    col.data.insert(uuid=uid, properties=props, vector=point.vector)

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
            wq = _require("weaviate.classes.query", "weaviate-client")
            col = client.collections.get(self._class_name(collection))
            filters = None
            if filter:
                conditions = [
                    wq.Filter.by_property(key).equal(value)
                    for key, value in filter.items()
                ]
                filters = conditions[0]
                for condition in conditions[1:]:
                    filters = filters & condition
            result = col.query.near_vector(
                near_vector=vector,
                limit=top_k,
                filters=filters,
                return_metadata=wq.MetadataQuery(distance=True),
            )
            hits: list[SearchHit] = []
            for obj in result.objects:
                props = dict(obj.properties or {})
                orig_id = str(props.pop(_ORIG_ID_PROP, obj.uuid))
                distance = 0.0
                if obj.metadata is not None and obj.metadata.distance is not None:
                    distance = float(obj.metadata.distance)
                hits.append(
                    SearchHit(id=orig_id, score=1.0 - distance, payload=props)
                )
            return hits

        return await self._run(_do, f"search({collection}, top_k={top_k})")

    async def delete(self, collection: str, ids: list[str]) -> None:
        def _do() -> None:
            client = self._get_client()
            wq = _require("weaviate.classes.query", "weaviate-client")
            col = client.collections.get(self._class_name(collection))
            col.data.delete_many(
                where=wq.Filter.by_property(_ORIG_ID_PROP).contains_any(ids)
            )

        await self._run(_do, f"delete({collection}, {len(ids)} ids)")

    async def count(self, collection: str) -> int:
        def _do() -> int:
            client = self._get_client()
            col = client.collections.get(self._class_name(collection))
            agg = col.aggregate.over_all(total_count=True)
            return int(agg.total_count or 0)

        return await self._run(_do, f"count({collection})")

    async def drop_collection(self, name: str) -> None:
        def _do() -> None:
            client = self._get_client()
            client.collections.delete(self._class_name(name))

        await self._run(_do, f"drop_collection({name})")

    async def health_check(self) -> None:
        def _do() -> None:
            client = self._get_client()
            if not client.is_ready():
                raise RuntimeError("Weaviate 未就绪（is_ready() 返回 False）")

        await self._run(_do, "health_check")
