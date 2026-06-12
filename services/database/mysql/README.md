# mysql — Database provider（A 档，PENDING）

客户可选的数据库 provider；本项目默认 postgres，切换不改业务代码（统一接口层）。

## 激活方式

```
DATABASE_PROVIDER=mysql
DB_HOST=mysql           # compose 服务名；客户自管实例时改为其地址
DB_PORT=17002           # 复用端口段 +2 槽位（容器内 3306）
DB_USER / DB_PASSWORD / DB_NAME / DB_POOL_SIZE / DB_SSL_MODE
```

## 说明

- 镜像：`mysql:8.4`；字符集强制 utf8mb4；数据卷 `knowledge-atlas_mysql_data`
- 测试：A 档——CI 真实容器集成测试（适配器补齐时启用）
- 已知限制：适配器 PENDING（见项目 `.agent.md` Service 表），首个交付 tag 前补齐
