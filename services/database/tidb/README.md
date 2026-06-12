# tidb — Database provider（A 档，PENDING）

MySQL 协议兼容的分布式数据库；适配器走 MySQL 方言 + TiDB 差异处理（自增 ID 不连续、部分 DDL 限制）。

## 激活方式

```
DATABASE_PROVIDER=tidb
DB_HOST=tidb            # compose 服务名；生产为客户 TiDB 集群入口
DB_PORT=17002           # 复用端口段 +2 槽位（容器内 4000）
DB_USER / DB_PASSWORD / DB_NAME / DB_POOL_SIZE / DB_SSL_MODE
```

## 说明

- 本目录 snippet 为单节点演示拓扑（CI 集成测试用）；生产环境由客户自管 PD + TiKV + TiDB 集群
- 测试：A 档——CI 真实容器集成测试（适配器补齐时启用）
- 已知限制：适配器 PENDING；Alembic migration 需验证 TiDB DDL 兼容性后回填记录
