# 数据流图

> TODO(bootstrap)：补 Mermaid 时序图；先列三大核心流程的文字骨架。

## 提纲

1. **ingest 流**：上传文档 → 对象存储（knowledge-atlas-sources）→ 解析 / 分块 → embedding（LLM 供应商 API）
   → qdrant upsert（knowledge_atlas_chunks）→ LLM 整合 / 更新 wiki 页面 → postgres（sources / wiki_pages）
2. **query 流**：用户提问 → agentic 检索（wiki 页读取 + qdrant 向量检索混合）→ 组装上下文
   → LLM 供应商生成回答 → chat_messages 落库 → 前端流式展示
3. **lint 流**：周期 / 手动触发 → LLM 巡检 wiki 页（矛盾 / 孤页 / 缺口）→ 生成 lint 报告 → 前端提示待处理项
4. **PII 流动**：无 PII；LLM API Key 仅在 backend 内存解密后用于外呼，不入日志（数据保护见 operations/data-protection.md）
5. Service 间协议：postgres（SQL/asyncpg）、qdrant（HTTP）、redis（RESP）、对象存储（统一接口，本地 IO 或 S3 协议）
