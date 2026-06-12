# 06 — 备份恢复

> TODO(bootstrap)：必须在干净环境恢复演练后用实测命令回填定稿。

## 提纲

1. 客户负责的备份范围：数据库 / 对象存储（文档原件）/ 向量库 / `.env` 配置（脱敏）
2. 推荐策略与频次：每日自动 + 升级前强制；保留 30 天
3. 备份命令：`bash deploy/backup.sh`；cron 模板：`0 3 * * * cd /opt/knowledge-atlas && bash deploy/backup.sh`
4. 恢复演练步骤（演练后回填：DB gunzip|psql / redis 换 RDB / 文档目录回拷 / qdrant snapshot restore）
5. RPO / RTO 估算：RPO ≤ 24h（每日备份）；RTO 实测回填（预期 < 30 分钟）
