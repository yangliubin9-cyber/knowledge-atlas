# qdrant — 默认 Vector DB provider（A 档）

knowledge-atlas 的默认向量库。开发依赖由根 `docker-compose.dev.yml` 启动。

## 激活方式

```
VECTOR_DB_PROVIDER=qdrant
# endpoint：compose 内 http://qdrant:6333；宿主机 http://localhost:17007
EMBEDDING_DIM=1536
```

## 说明

- collection：`knowledge_atlas_chunks`，dim=1536，metric=cosine（由后端启动时确保存在，幂等）
- 数据卷 `knowledge-atlas_qdrant_data`；备份用 qdrant snapshot API（见 ADR-0000005 与 backup-restore 手册）
- 测试：A 档——CI 起真实 qdrant 容器跑集成测试
- gRPC 端口（6334）默认不映射宿主机；需要时用端口段 +9（17009）
