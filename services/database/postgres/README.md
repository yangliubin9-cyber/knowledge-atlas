# postgres — 默认 Database provider（A 档）

knowledge-atlas 的默认数据库。开发依赖由根 `docker-compose.dev.yml` 启动；客户 compose 交付物使用本目录 `compose.yml.snippet` 同款配置。

## 激活方式

```
DATABASE_PROVIDER=postgres
DB_HOST=postgres        # compose 服务名；客户自管实例时改为其地址
DB_PORT=17002           # 端口段 +2（容器内 5432）
DB_USER / DB_PASSWORD / DB_NAME / DB_POOL_SIZE / DB_SSL_MODE
```

## 说明

- 镜像：`postgres:16-alpine`；数据卷 `knowledge-atlas_postgres_data`
- 备份：`deploy/backup.sh` 用 `pg_dump | gzip` + 完整性校验；恢复见 `docs/operations/backup-restore.md`
- 测试：A 档——CI 以真实容器（testcontainers）跑集成测试
- SSL：生产建议 `DB_SSL_MODE=require` 及以上；与客户自管实例对接时按其证书策略配置
