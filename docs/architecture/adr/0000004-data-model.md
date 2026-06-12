# ADR-0000004: 数据模型 — 5 张核心表 + wiki 页模型 + 单向量 collection

## Status

Accepted（2026-06-12）

## Context

按 Karpathy LLM-Wiki 三层模型组织知识：原始资料（证据层）→ wiki 页面（正文层）→ schema
（组织约定层）。需要同时支撑结构化查询（postgres）与语义检索（向量库），且数据模型须在
4 个数据库 provider（postgres/mysql/oracle/tidb）方言下可移植（Alembic 管理 migration）。

## Decision

关系库 5 张核心表（SQLAlchemy 2 声明式，主键用应用生成的 ULID 字符串以兼容各方言）：

| 表 | 职责 | 关键字段 |
|----|------|----------|
| `sources` | 原始文档元数据 | id, filename, mime, size, storage_key, status(uploaded/ingesting/done/failed), created_at |
| `wiki_pages` | wiki 页面 | id, slug, title, content_md, links(json), status(active/orphan/conflict), updated_at |
| `chat_sessions` | 对话会话 | id, title, created_at |
| `chat_messages` | 对话消息 | id, session_id(FK), role, content, citations(json), created_at |
| `llm_providers` | LLM 供应商配置 | id, name, kind, base_url, api_key_encrypted, model_default, enabled |

- wiki 页模型：正文 Markdown + 页间互链（links json 冗余存储，便于 lint 找孤页 / 断链）；
  schema 约定（命名 / 分类规则）以特殊 wiki 页 `schema` 存放，不单建表
- 向量层：**单 collection** `knowledge_atlas_chunks`（dim=1536, metric=cosine），
  payload 携带 source_id / wiki_page_id / chunk_index / text，区分证据层与正文层分块
- Source 删除级联：DB 记录 + 对象存储文件 + 向量 chunk 同步清理（见 data-deletion-workflow）

## Consequences

- 正面：表少、关系浅，方言移植成本低；单 collection 简化 10 个向量 provider 的适配器实现；
  links 冗余使 lint 不必全文解析
- 负面：links json 与正文存在双写一致性要求（ingest/编辑时同事务更新）；
  单 collection 依赖 payload 过滤，超大规模下性能弱于分 collection（个人规模可接受）
- 中性：ULID 字符串主键牺牲少量索引性能换取跨方言一致性

## Alternatives Considered

- **wiki 存文件系统（git 仓库式）**：贴近 Karpathy 原型，但跨 provider 备份 / 检索 / 事务一致性都要自建，放弃
- **每 Source 一个向量 collection**：隔离好但 collection 爆炸、跨库检索复杂，放弃
- **pgvector 单库合一**：postgres 下最简，但铁律二要求支持非 postgres 数据库 provider，向量必须独立分类
