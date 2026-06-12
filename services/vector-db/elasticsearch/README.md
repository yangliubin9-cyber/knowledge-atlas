# elasticsearch — Vector DB provider（A 档，PENDING）

## 激活方式

```
VECTOR_DB_PROVIDER=elasticsearch
VECTOR_DB_PASSWORD=         # SECRET（elastic 用户密码）
# endpoint：compose 内 http://elasticsearch:9200；宿主机 http://localhost:17007（复用 +7 槽位）
EMBEDDING_DIM=1536
```

## 说明

- 用 dense_vector 字段（`knowledge_atlas_chunks` index，dims=1536，similarity=cosine）+ kNN search
- 单节点演示拓扑；生产建议客户集群部署
- 测试：A 档——CI 真实容器集成测试
- 已知限制：适配器 PENDING，首个交付 tag 前补齐；ES license 注意用 basic（免费档）功能集
