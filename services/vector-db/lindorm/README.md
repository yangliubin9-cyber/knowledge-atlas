# lindorm — Vector DB provider（阿里云 Lindorm 向量引擎，B 档，PENDING）

仅云端托管，无 compose 片段；客户使用自己的 Lindorm 实例（开通向量引擎）。

## 配置字段

```
VECTOR_DB_PROVIDER=lindorm
VECTOR_DB_ENDPOINT=         # Lindorm 向量引擎访问地址
VECTOR_DB_USERNAME= / VECTOR_DB_PASSWORD=    # SECRET
EMBEDDING_DIM=1536
```

## 说明

- 索引 / 集合约定 `knowledge_atlas_chunks`（dim=1536，metric=cosine）
- 测试：B 档——适配器 + mock / 录制回放单测

## 已知限制

- **未经真实实例验证**：B 档 provider，尚未在真实 Lindorm 实例上验证；
  首个选用客户部署时在客户环境补验并回填本节
- 适配器 PENDING，首个交付 tag 前补齐
