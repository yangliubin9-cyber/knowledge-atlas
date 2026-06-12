# 备份 / 恢复手册

> TODO(bootstrap)：恢复演练后回填实测步骤；策略总纲见 ADR-0000005。

## 提纲

1. 备份范围：postgres（pg_dump+gzip+校验）/ redis（BGSAVE 拷 RDB）/ 对象存储目录（knowledge-atlas-sources）/ qdrant snapshot / 脱敏配置
2. 备份命令：`bash deploy/backup.sh` → `backups/<UTC时间戳>/` + SHA256SUMS
3. 推荐频次：每日 1 次 + 每次升级前强制
4. 恢复演练步骤（gunzip | psql / 停 redis 换 RDB / 对象目录回拷 / qdrant snapshot restore——演练后回填命令）
5. 保留期：本地 30 天；异地副本（个人使用：另一块磁盘 / 网盘加密归档）
