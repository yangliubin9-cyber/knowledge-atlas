"""Vector DB 统一接口与跨适配器共享工具。"""
from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class VectorPoint:
    id: str
    vector: list[float]
    payload: dict


@dataclass
class SearchHit:
    id: str
    score: float
    payload: dict


# ---- 距离度量别名归一（各适配器先 normalize 再做 canonical -> SDK 映射） ----
_METRIC_ALIASES = {
    "cosine": "cosine",
    "l2": "l2",
    "euclid": "l2",
    "euclidean": "l2",
    "ip": "ip",
    "dot": "ip",
    "inner_product": "ip",
}


def normalize_metric(metric: str) -> str:
    """把距离度量别名归一为 canonical："cosine" | "l2" | "ip"（未知别名回退 cosine）。"""
    return _METRIC_ALIASES.get((metric or "").strip().lower(), "cosine")


# ---- es / opensearch 共享：索引名清洗与 payload 映射 ----
INDEX_SANITIZE_RE = re.compile(r"[^a-z0-9_\-]")


def index_name(name: str) -> str:
    """collection 名转合法索引名：小写并替换非法字符为 '_'。"""
    return INDEX_SANITIZE_RE.sub("_", name.lower())


# payload.* 字符串子字段映射为 keyword，以支持 term 精确过滤
PAYLOAD_DYNAMIC_TEMPLATES = [
    {
        "payload_strings_as_keyword": {
            "path_match": "payload.*",
            "match_mapping_type": "string",
            "mapping": {"type": "keyword"},
        }
    }
]


class VectorDBAdapter(ABC):
    @abstractmethod
    async def ensure_collection(self, name: str, dim: int, metric: str) -> None: ...

    @abstractmethod
    async def upsert(self, collection: str, points: list[VectorPoint]) -> None: ...

    @abstractmethod
    async def search(
        self, collection: str, vector: list[float], top_k: int, filter: dict | None = None
    ) -> list[SearchHit]: ...

    @abstractmethod
    async def delete(self, collection: str, ids: list[str]) -> None: ...

    @abstractmethod
    async def count(self, collection: str) -> int: ...

    @abstractmethod
    async def drop_collection(self, name: str) -> None: ...

    @abstractmethod
    async def health_check(self) -> None: ...
