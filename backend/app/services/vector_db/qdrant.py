"""Qdrant 向量库适配器（qdrant-client AsyncQdrantClient）。"""
from __future__ import annotations

from qdrant_client import AsyncQdrantClient
from qdrant_client import models as qmodels

from app.services.vector_db.base import SearchHit, VectorDBAdapter, VectorPoint

_METRIC_MAP = {
    "cosine": qmodels.Distance.COSINE,
    "dot": qmodels.Distance.DOT,
    "euclid": qmodels.Distance.EUCLID,
}


class QdrantVectorDBAdapter(VectorDBAdapter):
    def __init__(self, settings):
        self._settings = settings
        self._client = AsyncQdrantClient(
            url=f"http://{settings.VECTOR_DB_HOST}:{settings.VECTOR_DB_PORT}",
            api_key=settings.VECTOR_DB_API_KEY or None,
            timeout=10,
        )

    @staticmethod
    def _build_filter(filter: dict | None) -> qmodels.Filter | None:
        if not filter:
            return None
        return qmodels.Filter(
            must=[
                qmodels.FieldCondition(key=k, match=qmodels.MatchValue(value=v))
                for k, v in filter.items()
            ]
        )

    async def ensure_collection(self, name: str, dim: int, metric: str) -> None:
        if await self._client.collection_exists(collection_name=name):
            return
        distance = _METRIC_MAP.get(metric.strip().lower())
        if distance is None:
            raise ValueError(f"unsupported vector distance metric: {metric!r}")
        await self._client.create_collection(
            collection_name=name,
            vectors_config=qmodels.VectorParams(size=dim, distance=distance),
        )

    async def upsert(self, collection: str, points: list[VectorPoint]) -> None:
        if not points:
            return
        await self._client.upsert(
            collection_name=collection,
            points=[
                qmodels.PointStruct(id=p.id, vector=p.vector, payload=p.payload)
                for p in points
            ],
            wait=True,
        )

    async def search(
        self, collection: str, vector: list[float], top_k: int, filter: dict | None = None
    ) -> list[SearchHit]:
        resp = await self._client.query_points(
            collection_name=collection,
            query=vector,
            limit=top_k,
            query_filter=self._build_filter(filter),
            with_payload=True,
        )
        return [
            SearchHit(id=str(p.id), score=float(p.score), payload=dict(p.payload or {}))
            for p in resp.points
        ]

    async def delete(self, collection: str, ids: list[str]) -> None:
        if not ids:
            return
        await self._client.delete(
            collection_name=collection,
            points_selector=qmodels.PointIdsList(points=list(ids)),
            wait=True,
        )

    async def count(self, collection: str) -> int:
        result = await self._client.count(collection_name=collection, exact=True)
        return int(result.count)

    async def drop_collection(self, name: str) -> None:
        await self._client.delete_collection(collection_name=name)

    async def health_check(self) -> None:
        await self._client.get_collections()

    async def aclose(self) -> None:
        await self._client.close()


Adapter = QdrantVectorDBAdapter
