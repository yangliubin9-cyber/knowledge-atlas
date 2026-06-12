# 升级 / 回滚手册

> TODO(bootstrap)：随首次版本升级演练回填实测命令与预期输出。

## 提纲

1. 升级前置条件：`deploy/backup.sh` 强制备份 / 个人使用无需客户告知 / 不可逆 migration 需停写窗口
2. 升级步骤：`bash deploy/upgrade.sh <新tag>`（5 步：备份 → 拉镜像 → migration → 滚动启动 → 烟雾测试）
3. 回滚步骤：`bash deploy/rollback.sh <旧tag>`（只切镜像不动 DB，前提 migration N-1 兼容）
4. 失败处理：readyz 不就绪 → 看 troubleshooting.md；不可逆 migration 走前滚修复
5. 预估时长 + 回滚阈值（基准演练后回填）
