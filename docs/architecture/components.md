# 组件图与职责

> TODO(bootstrap)：补 Mermaid 组件图与部署拓扑图；先列组件职责骨架。

## 提纲

| 组件 | 职责 | 接口 | 依赖 | 失败模式 |
|------|------|------|------|----------|
| frontend（React SPA） | Atlas 风格 UI：首页/对话/供应商/设置 + wiki 浏览 | HTTP → /api/v1 | backend | 后端不可达 → 全局错误态 |
| backend（FastAPI） | ingest / query / lint 三操作编排 + 统一接口层 | REST /api/v1；三探针；/metrics | 下列四类 Service + LLM 供应商 API | 依赖失联 → readyz 失败 |
| 统一接口层（app/services/） | database / object-storage / vector-db / cache 适配器 | Python Protocol | 各 provider | provider 错误归一化 |
| LLM 供应商层（业务模块） | 多供应商对话 / 嵌入调用（配置存库，非铁律二分类） | 内部接口 | 外部 LLM API | 超时 / 限流 → PROVIDER_TEST_FAILED |
| postgres | 结构化数据（5 张表） | SQL | - | 连接失败 → 服务不可用 |
| qdrant | 向量检索（knowledge_atlas_chunks） | HTTP 6333 | - | 检索降级（仅 wiki 全文） |
| redis | 缓存 / 任务状态 | RESP | - | 缓存穿透 → 直查 DB |
| 对象存储（local 默认） | 原始文档存储 | 统一接口 | - | 上传 / 下载失败 |
