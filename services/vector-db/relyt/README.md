# relyt — Vector DB provider（Relyt / pgvectors 云数仓，B 档，PENDING）

仅云端托管，无 compose 片段；客户使用自己的 Relyt 实例。

## 配置字段

```
VECTOR_DB_PROVIDER=relyt
VECTOR_DB_HOST=             # Relyt 实例连接地址
VECTOR_DB_PORT=5432
VECTOR_DB_USER= / VECTOR_DB_PASSWORD=    # SECRET
VECTOR_DB_NAME=
EMBEDDING_DIM=1536
```

## 说明

- PostgreSQL 协议 + pgvectors 兼容语法；表 / 索引约定同 pgvecto-rs（`knowledge_atlas_chunks`，cosine）
- 测试：B 档——适配器 + mock / 录制回放单测

## 已知限制

- **未经真实实例验证**：B 档 provider，尚未在真实 Relyt 实例上验证；
  首个选用客户部署时在客户环境补验并回填本节
- 适配器 PENDING，首个交付 tag 前补齐
