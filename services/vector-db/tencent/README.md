# tencent — Vector DB provider（腾讯云向量数据库 VectorDB，B 档，PENDING）

仅云端托管，无 compose 片段；客户使用自己的腾讯云向量数据库实例。

## 配置字段

```
VECTOR_DB_PROVIDER=tencent
VECTOR_DB_ENDPOINT=         # 实例访问地址（http://10.x.x.x:80 内网或外网域名）
VECTOR_DB_USERNAME=         # 账号（默认 root）
VECTOR_DB_API_KEY=          # SECRET
EMBEDDING_DIM=1536
```

## 说明

- collection `knowledge_atlas_chunks`，metric=cosine；database 由适配器初始化时创建
- 测试：B 档——适配器 + mock / 录制回放单测

## 已知限制

- **未经真实实例验证**：B 档 provider，尚未在真实腾讯云 VectorDB 实例上验证；
  首个选用客户部署时在客户环境补验并回填本节
- 适配器 PENDING，首个交付 tag 前补齐
