# services/vector-db — 向量数据库分类（knowledge-atlas）

本目录只放部署配置 / compose 片段 / 初始化脚本，**禁止业务代码**（适配器代码在 `backend/app/services/vector_db/`）。

## 选型

- **默认激活 provider：qdrant**（自托管轻量、HTTP API 简洁，适合个人知识库规模）
- 铁律二：启用本分类即须实现全部 10 个 provider 适配器，通过 `VECTOR_DB_PROVIDER` 切换：

| Provider | 档位 | 状态 | 目录 |
|----------|------|------|------|
| qdrant | A（容器化集成测试） | 默认激活 | [qdrant/](qdrant/) |
| weaviate / milvus / opensearch / elasticsearch / pgvecto-rs | A | PENDING | 各同名目录（含 compose.yml.snippet） |
| relyt / tencent / analyticdb / lindorm | B（仅云端） | PENDING | 各同名目录（README 含 B 档声明） |

## 本项目向量约定

- **EMBEDDING_DIM = 1536**（默认 embedding 维度；换 embedding 模型需重建 collection 并全量重嵌入）
- **metric = cosine**（距离度量统一余弦相似度）
- **collection 命名：`knowledge_atlas_chunks`**（wiki 页面 / 原始文档分块向量统一入此 collection，
  以 payload/metadata 区分 chunk 来源：source_id / wiki_page_id / chunk_index）

## 切换字段

```
VECTOR_DB_PROVIDER=qdrant | weaviate | milvus | relyt | pgvecto-rs | tencent | opensearch | elasticsearch | analyticdb | lindorm
EMBEDDING_DIM=1536
# 各 provider 的 endpoint / 凭证字段见对应子目录 README
```

## 约定

- 同一时刻只激活一个 provider；自托管 provider 宿主机端口统一映射到 **17007**（端口段 +7；qdrant gRPC 需要时用 +9 槽位）
- 数据卷：具名卷 `knowledge-atlas_<service>_data`
- 统一接口（create_collection / upsert / search / delete / count 等）见 `Project-Docs/03-Services/vector-db.md`
