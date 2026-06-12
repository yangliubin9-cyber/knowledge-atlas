"""阿里云 AnalyticDB for PostgreSQL 向量适配器（provider: analyticdb）。

档位     : B 档 —— 未经真实实例验证（无 AnalyticDB 实例），交付前需在客户环境实测。
SDK      : sqlalchemy[asyncio] + asyncpg（同 pgvecto-rs provider）
协议     : AnalyticDB for PostgreSQL（ADB PG）提供 pgvector 兼容的 vector 数据类型
           与距离算子，直接复用 pgvecto_rs 的 PostgreSQL + vector 实现。
配置字段 : 同 pgvecto-rs——VECTOR_DB_HOST / VECTOR_DB_PORT / VECTOR_DB_API_KEY（作密码）/
           VECTOR_DB_USER（兜底 'postgres'）/ VECTOR_DB_NAME（兜底 'postgres'）/
           EMBEDDING_DIM / VECTOR_DISTANCE_METRIC
与 pgvecto.rs 的差异（注释说明）:
- 扩展名为 'vector'（pgvector 兼容），ADB PG 实例通常需在控制台开通向量引擎，
  CREATE EXTENSION 无权限时静默跳过（基类已兼容）。
- ADB PG 推荐其私有 FastANN 索引（CREATE INDEX ... USING ann），与社区 pgvector 的
  hnsw/ivfflat DDL 不同，因此本适配器只建表不建索引，索引交由 DBA/迁移脚本。
- ADB PG 为 MPP 分布式架构，主键表默认按 id 分布，count(*) 为全局聚合，代价高于单机 PG。
"""

from __future__ import annotations

from .pgvecto_rs import Adapter as _PgVectorAdapter


class Adapter(_PgVectorAdapter):
    """AnalyticDB for PostgreSQL 适配器：复用 pgvecto_rs 实现。"""

    _PROVIDER: str = "AnalyticDB for PostgreSQL"
    # ADB PG 走 pgvector 兼容协议，扩展名固定为 'vector'
    _EXTENSION_CANDIDATES: tuple[str, ...] = ("vector",)
