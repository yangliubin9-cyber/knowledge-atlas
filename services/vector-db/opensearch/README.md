# opensearch — Vector DB provider（A 档，PENDING）

## 激活方式

```
VECTOR_DB_PROVIDER=opensearch
VECTOR_DB_PASSWORD=         # SECRET（admin 初始密码）
# endpoint：compose 内 https://opensearch:9200；宿主机 https://localhost:17007（复用 +7 槽位）
EMBEDDING_DIM=1536
```

## 说明

- 用 knn 索引（`knowledge_atlas_chunks` index，knn_vector dim=1536，space_type=cosinesimil）
- 单节点演示拓扑；生产建议客户三节点集群
- 测试：A 档——CI 真实容器集成测试
- 已知限制：适配器 PENDING，首个交付 tag 前补齐
