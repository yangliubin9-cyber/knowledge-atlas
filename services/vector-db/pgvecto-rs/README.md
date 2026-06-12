# pgvecto-rs — Vector DB provider（A 档，PENDING）

PostgreSQL `vectors` 扩展形态的向量库；本目录部署的是**独立向量专用 Postgres 实例**，
不与 Database 分类的业务 postgres 共用（铁律一实例隔离）。

## 激活方式

```
VECTOR_DB_PROVIDER=pgvecto-rs
VECTOR_DB_USER / VECTOR_DB_PASSWORD / VECTOR_DB_NAME    # SECRET
# endpoint：compose 内 pgvecto-rs:5432；宿主机 localhost:17007（复用 +7 槽位）
EMBEDDING_DIM=1536
```

## 说明

- 表 `knowledge_atlas_chunks`（vector(1536) 列 + vector_cos_ops 索引，metric=cosine）
- 测试：A 档——CI 真实容器集成测试
- 已知限制：适配器 PENDING，首个交付 tag 前补齐
