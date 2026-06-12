"""pgvecto.rs 向量数据库适配器（provider: pgvecto-rs）。

档位     : A 档
SDK      : sqlalchemy[asyncio] + asyncpg（核心依赖已含，仍按统一懒加载写法处理）
协议     : PostgreSQL + pgvector 兼容向量类型（pgvecto.rs 扩展名 'vectors'，
           SQL 语法与 pgvector 兼容：vector(dim) 类型 + <=> / <-> / <#> 距离算子）
配置字段 : VECTOR_DB_HOST / VECTOR_DB_PORT / VECTOR_DB_API_KEY（作密码）/
           VECTOR_DB_USER（settings 无此字段时兜底 'postgres'）/
           VECTOR_DB_NAME（settings 无此字段时兜底 'postgres'）/
           EMBEDDING_DIM / VECTOR_DISTANCE_METRIC
表结构   : CREATE TABLE IF NOT EXISTS {collection}
           (id text PRIMARY KEY, embedding vector(dim), payload jsonb)
检索     : ORDER BY embedding <op> 查询向量 LIMIT k
           （<=> 余弦距离 / <-> L2 距离 / <#> 负内积，按 VECTOR_DISTANCE_METRIC 选择）
filter   : payload @> 过滤条件::jsonb（顶层字段精确匹配语义）
score    : cosine → 1 - distance；l2 / ip → 取负距离（统一越大越相似）
已知限制 :
- collection 名仅允许 [A-Za-z_][A-Za-z0-9_]*，否则抛 RuntimeError（防 SQL 注入）。
- 不自动建向量索引（pgvecto.rs 与 pgvector 索引 DDL 语法不同，交由 DBA/迁移脚本）。
- CREATE EXTENSION 失败（无权限/已预装）不阻断，建表时再暴露真实错误。
"""

from __future__ import annotations

import importlib
import json
import re
from typing import Any
from urllib.parse import quote_plus

from .base import SearchHit, VectorDBAdapter, VectorPoint

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _require(module: str, pip_package: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（PostgreSQL 向量协议 provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


def _ident(name: str) -> str:
    """SQL 标识符白名单校验（collection 名直接拼入 SQL，必须先校验）。"""
    if not _IDENT_RE.match(name):
        raise RuntimeError(
            f"非法 collection 名 {name!r}：仅允许字母/数字/下划线且不能以数字开头"
        )
    return name


def _vector_literal(vector: list[float]) -> str:
    """把向量序列化为 pgvector 文本字面量，如 '[0.1, 0.2]'。"""
    return json.dumps([float(value) for value in vector])


class Adapter(VectorDBAdapter):
    """PostgreSQL + vector 扩展适配器（pgvecto.rs；relyt / analyticdb 复用本实现）。"""

    _PROVIDER: str = "pgvecto.rs"
    # 依次尝试创建的扩展名；pgvecto.rs 为 'vectors'，pgvector 兼容环境为 'vector'
    _EXTENSION_CANDIDATES: tuple[str, ...] = ("vectors", "vector")

    def __init__(self, settings: Any) -> None:
        self._settings = settings
        self._engine: Any = None

    # ------------------------------------------------------------- 内部工具
    def _get_engine(self) -> Any:
        if self._engine is None:
            sa_asyncio = _require(
                "sqlalchemy.ext.asyncio", "sqlalchemy[asyncio] asyncpg"
            )
            _require("asyncpg", "asyncpg")
            s = self._settings
            user = quote_plus(str(getattr(s, "VECTOR_DB_USER", "postgres")))
            password = quote_plus(str(getattr(s, "VECTOR_DB_API_KEY", "") or ""))
            database = str(getattr(s, "VECTOR_DB_NAME", "postgres"))
            url = (
                f"postgresql+asyncpg://{user}:{password}"
                f"@{s.VECTOR_DB_HOST}:{s.VECTOR_DB_PORT}/{database}"
            )
            self._engine = sa_asyncio.create_async_engine(url, pool_pre_ping=True)
        return self._engine

    def _operator(self) -> str:
        metric = str(
            getattr(self._settings, "VECTOR_DISTANCE_METRIC", "cosine") or "cosine"
        ).lower()
        if metric in {"l2", "euclid", "euclidean"}:
            return "<->"
        if metric in {"ip", "dot", "inner_product"}:
            return "<#>"
        return "<=>"

    @staticmethod
    def _score(distance: float, operator: str) -> float:
        """统一 score 语义：越大越相似。"""
        if operator == "<=>":
            return 1.0 - distance
        # <-> 返回 L2 距离、<#> 返回负内积，都取负使其单调递增
        return -distance

    # ------------------------------------------------------------- 接口实现
    async def ensure_collection(self, name: str, dim: int, metric: str) -> None:
        table = _ident(name)
        engine = self._get_engine()
        sqlalchemy = _require("sqlalchemy", "sqlalchemy[asyncio]")
        text = sqlalchemy.text
        # 扩展可能已由 DBA 预装或当前用户无创建权限——失败不阻断，建表时再暴露真实错误
        for extension in self._EXTENSION_CANDIDATES:
            try:
                async with engine.begin() as conn:
                    await conn.execute(
                        text(f'CREATE EXTENSION IF NOT EXISTS "{extension}"')
                    )
                break
            except Exception:
                continue
        try:
            async with engine.begin() as conn:
                await conn.execute(
                    text(
                        f"CREATE TABLE IF NOT EXISTS {table} ("
                        f"id text PRIMARY KEY, "
                        f"embedding vector({int(dim)}), "
                        f"payload jsonb)"
                    )
                )
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(
                f"{self._PROVIDER} ensure_collection({name}) 失败：{exc}"
            ) from exc

    async def upsert(self, collection: str, points: list[VectorPoint]) -> None:
        table = _ident(collection)
        engine = self._get_engine()
        sqlalchemy = _require("sqlalchemy", "sqlalchemy[asyncio]")
        sql = sqlalchemy.text(
            f"INSERT INTO {table} (id, embedding, payload) "
            f"VALUES (:id, CAST(:vec AS vector), CAST(:payload AS jsonb)) "
            f"ON CONFLICT (id) DO UPDATE SET "
            f"embedding = EXCLUDED.embedding, payload = EXCLUDED.payload"
        )
        try:
            async with engine.begin() as conn:
                for point in points:
                    await conn.execute(
                        sql,
                        {
                            "id": point.id,
                            "vec": _vector_literal(point.vector),
                            "payload": json.dumps(
                                point.payload, ensure_ascii=False
                            ),
                        },
                    )
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(
                f"{self._PROVIDER} upsert({collection}, {len(points)} points) "
                f"失败：{exc}"
            ) from exc

    async def search(
        self,
        collection: str,
        vector: list[float],
        top_k: int,
        filter: dict | None = None,
    ) -> list[SearchHit]:
        table = _ident(collection)
        engine = self._get_engine()
        sqlalchemy = _require("sqlalchemy", "sqlalchemy[asyncio]")
        operator = self._operator()
        where = ""
        params: dict[str, Any] = {"vec": _vector_literal(vector), "k": int(top_k)}
        if filter:
            where = "WHERE payload @> CAST(:filter AS jsonb)"
            params["filter"] = json.dumps(filter, ensure_ascii=False)
        sql = sqlalchemy.text(
            f"SELECT id, payload, embedding {operator} CAST(:vec AS vector) "
            f"AS distance FROM {table} {where} "
            f"ORDER BY embedding {operator} CAST(:vec AS vector) LIMIT :k"
        )
        try:
            async with engine.connect() as conn:
                rows = (await conn.execute(sql, params)).all()
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(
                f"{self._PROVIDER} search({collection}, top_k={top_k}) 失败：{exc}"
            ) from exc
        hits: list[SearchHit] = []
        for row in rows:
            payload = row[1]
            if isinstance(payload, str):
                payload = json.loads(payload)
            distance = float(row[2])
            hits.append(
                SearchHit(
                    id=str(row[0]),
                    score=self._score(distance, operator),
                    payload=dict(payload or {}),
                )
            )
        return hits

    async def delete(self, collection: str, ids: list[str]) -> None:
        table = _ident(collection)
        engine = self._get_engine()
        sqlalchemy = _require("sqlalchemy", "sqlalchemy[asyncio]")
        sql = sqlalchemy.text(f"DELETE FROM {table} WHERE id IN :ids").bindparams(
            sqlalchemy.bindparam("ids", expanding=True)
        )
        try:
            async with engine.begin() as conn:
                await conn.execute(sql, {"ids": list(ids)})
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(
                f"{self._PROVIDER} delete({collection}, {len(ids)} ids) 失败：{exc}"
            ) from exc

    async def count(self, collection: str) -> int:
        table = _ident(collection)
        engine = self._get_engine()
        sqlalchemy = _require("sqlalchemy", "sqlalchemy[asyncio]")
        try:
            async with engine.connect() as conn:
                result = await conn.execute(
                    sqlalchemy.text(f"SELECT count(*) FROM {table}")
                )
                return int(result.scalar_one())
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(
                f"{self._PROVIDER} count({collection}) 失败：{exc}"
            ) from exc

    async def drop_collection(self, name: str) -> None:
        table = _ident(name)
        engine = self._get_engine()
        sqlalchemy = _require("sqlalchemy", "sqlalchemy[asyncio]")
        try:
            async with engine.begin() as conn:
                await conn.execute(sqlalchemy.text(f"DROP TABLE IF EXISTS {table}"))
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(
                f"{self._PROVIDER} drop_collection({name}) 失败：{exc}"
            ) from exc

    async def health_check(self) -> None:
        engine = self._get_engine()
        sqlalchemy = _require("sqlalchemy", "sqlalchemy[asyncio]")
        try:
            async with engine.connect() as conn:
                await conn.execute(sqlalchemy.text("SELECT 1"))
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(
                f"{self._PROVIDER} health_check 失败：{exc}"
            ) from exc
