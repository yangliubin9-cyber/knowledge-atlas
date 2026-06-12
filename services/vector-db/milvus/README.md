# milvus — Vector DB provider（A 档，PENDING）

## 激活方式

```
VECTOR_DB_PROVIDER=milvus
# endpoint：compose 内 milvus:19530（gRPC）；宿主机 localhost:17007（复用 +7 槽位）
EMBEDDING_DIM=1536
```

## 说明

- snippet 为 standalone embedded 拓扑（演示 / CI）；生产大规模场景建议客户部署集群版（etcd + minio + 多节点）
- collection `knowledge_atlas_chunks`，metric=COSINE；数据卷 `knowledge-atlas_milvus_data`
- 测试：A 档——CI 真实容器集成测试（启动慢，start_period 60s）
- 已知限制：适配器 PENDING，首个交付 tag 前补齐
