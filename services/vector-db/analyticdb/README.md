# analyticdb — Vector DB provider（阿里云 AnalyticDB PostgreSQL 向量版，B 档，PENDING）

仅云端托管，无 compose 片段；客户使用自己的 AnalyticDB 实例。

## 配置字段

```
VECTOR_DB_PROVIDER=analyticdb
VECTOR_DB_HOST=             # AnalyticDB 实例连接地址
VECTOR_DB_PORT=5432
VECTOR_DB_USER= / VECTOR_DB_PASSWORD=    # SECRET
VECTOR_DB_NAME=
EMBEDDING_DIM=1536
```

## 说明

- PostgreSQL 协议 + fastann 向量索引；表约定 `knowledge_atlas_chunks`（dim=1536，cosine）
- 测试：B 档——适配器 + mock / 录制回放单测

## 已知限制

- **未经真实实例验证**：B 档 provider，尚未在真实 AnalyticDB 实例上验证；
  首个选用客户部署时在客户环境补验并回填本节
- 适配器 PENDING，首个交付 tag 前补齐
