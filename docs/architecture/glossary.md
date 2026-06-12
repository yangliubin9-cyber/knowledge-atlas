# 业务术语表

> TODO(bootstrap)：随域模型实现持续补充；新术语先登记本表再入代码命名。

| 术语 | 英文 / 代码名 | 定义 |
|------|---------------|------|
| 原始资料 | Source | 用户上传的原始文档（pdf/txt/md/docx），存对象存储，是知识的"证据层" |
| Wiki 页面 | WikiPage | LLM 从 Source 整合出的结构化知识页（Markdown + 互链），知识库的"正文层" |
| Schema | schema | wiki 页面的组织约定（命名 / 分类 / 互链规则），Karpathy 三层模型的最上层 |
| 摄取 | ingest | 文档 → 解析分块 → 嵌入 → 整合进 wiki 页面的全流程 |
| 问答 | query | 基于知识库的对话：agentic 读 wiki + 向量检索混合，引用来源作答 |
| 巡检 | lint | LLM 周期检查知识库：矛盾陈述 / 孤立页面 / 知识缺口，产出待处理报告 |
| 分块 | chunk | Source / WikiPage 切分出的向量化单元，存 `knowledge_atlas_chunks` collection |
| 供应商 | Provider（LLM） | LLM 接入配置（OpenAI 兼容 / Anthropic / Ollama 等），前端"供应商"页管理，API Key 加密存库 |
| 适配器 Provider | provider（Service） | 铁律二语境下五大分类的具体实现（postgres/qdrant/...），与 LLM 供应商是两个概念 |
| 对话 | ChatSession / ChatMessage | 一次问答会话及其消息记录 |
