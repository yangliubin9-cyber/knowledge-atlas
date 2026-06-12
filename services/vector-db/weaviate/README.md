# weaviate — Vector DB provider（A 档，PENDING）

## 激活方式

```
VECTOR_DB_PROVIDER=weaviate
# endpoint：compose 内 http://weaviate:8080；宿主机 http://localhost:17007（复用 +7 槽位）
EMBEDDING_DIM=1536
```

## 说明

- 向量由应用侧生成（vectorizer=none）；class 名映射 collection `knowledge_atlas_chunks`（Weaviate 命名要求首字母大写，适配器层转换为 `Knowledge_atlas_chunks` 并对外屏蔽）
- metric=cosine；数据卷 `knowledge-atlas_weaviate_data`
- 测试：A 档——CI 真实容器集成测试（适配器补齐时启用）
- 已知限制：适配器 PENDING，首个交付 tag 前补齐
