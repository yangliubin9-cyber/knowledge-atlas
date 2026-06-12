"""Relyt 向量数据库适配器（provider: relyt）。

档位     : B 档 —— 未经真实实例验证（无 Relyt 实例），交付前需在客户环境实测。
SDK      : sqlalchemy[asyncio] + asyncpg（同 pgvecto-rs provider）
协议     : Relyt（原阿里云 AnalyticDB PostgreSQL Serverless 演进产品）提供
           pgvector 兼容协议，直接复用 pgvecto_rs 的 PostgreSQL + vector 实现。
配置字段 : 同 pgvecto-rs——VECTOR_DB_HOST / VECTOR_DB_PORT / VECTOR_DB_API_KEY（作密码）/
           VECTOR_DB_USER（兜底 'postgres'）/ VECTOR_DB_NAME（兜底 'postgres'）/
           EMBEDDING_DIM / VECTOR_DISTANCE_METRIC
与 pgvecto.rs 的差异（注释说明）:
- 扩展名为 'vector'（pgvector 兼容），不是 pgvecto.rs 的 'vectors'；
  Relyt 云实例通常已预装，CREATE EXTENSION 无权限时静默跳过（基类已兼容）。
- 向量索引由 Relyt 侧（控制台 / DDL）管理，本适配器只建表不建索引。
- Relyt 对 jsonb @> 的下推优化与社区 PG 有差异，超大 payload 过滤性能需实测。
"""

from __future__ import annotations

from .pgvecto_rs import Adapter as _PgVectorAdapter


class Adapter(_PgVectorAdapter):
    """Relyt 适配器：复用 pgvecto_rs 的 PostgreSQL + vector 实现。"""

    _PROVIDER: str = "Relyt"
    # Relyt 走 pgvector 兼容协议，扩展名固定为 'vector'
    _EXTENSION_CANDIDATES: tuple[str, ...] = ("vector",)
