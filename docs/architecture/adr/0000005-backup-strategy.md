# ADR-0000005: 备份策略 — pg_dump + 对象存储目录归档 + qdrant snapshot

## Status

Accepted（2026-06-12）

## Context

知识库数据分布在四处：postgres（结构化）、对象存储（文档原件）、qdrant（向量）、redis（缓存）。
个人使用场景无专职运维，备份必须一条命令完成、可校验、可演练恢复；升级前强制备份（deploy/upgrade.sh 第 1 步）。

## Decision

`deploy/backup.sh` 一键备份到 `backups/<UTC时间戳>/`，内容与方法：

1. **postgres**：`pg_dump | gzip` + 三重校验（gzip -t / 体积下限 / dump 结尾标记）——数据真相源
2. **对象存储**：归档 `knowledge-atlas-sources` 目录（filesystem 模式直接 tar；minio 模式 `mc mirror` 后归档）
3. **qdrant**：snapshot API 导出 `knowledge_atlas_chunks` 快照
4. **redis**：BGSAVE 等待落盘后拷出 RDB（缓存数据，恢复非必需）
5. **配置**：`.env` 脱敏副本（去 PASSWORD/SECRET/TOKEN/KEY 行）
6. 全部产物生成 `SHA256SUMS`；任一步失败即非零退出，禁止假成功

频次：每日 cron + 升级前强制；保留 30 天；异地副本为另一磁盘 / 加密网盘归档。

## Consequences

- 正面：四类数据一致打包，单命令完成；校验和支持完整性核对；与 upgrade.sh 联动形成升级安全网
- 负面：向量可由 Source 重新 ingest 再生，备份 qdrant 属"省时间"而非"保数据"——但仍备份以缩短 RTO；
  各组件备份非同一时刻快照，存在秒级不一致窗口（个人场景可接受，恢复后跑一次 lint 校正）
- 中性：切换非默认 provider（mysql/云存储等）时，备份命令需按 provider 在 backup.sh 中扩展（脚本已留 TODO 位）

## Alternatives Considered

- **卷级快照（docker volume / LVM）**：恢复粒度粗、跨主机不可移植、无逻辑校验，放弃
- **WAL 归档 / PITR**：RPO 更优但运维复杂度高，个人使用每日备份 RPO ≤ 24h 已够
- **只备份 DB + 文档、向量全量重建**：RTO 取决于 LLM API 重嵌入速度与费用，不可控，放弃
