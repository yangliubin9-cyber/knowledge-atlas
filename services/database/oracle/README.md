# oracle — Database provider（B 档声明，PENDING）

## 为什么本目录没有 compose.yml.snippet

Oracle Database 官方镜像需要 Oracle 账号授权（OTN License）才能拉取，本项目交付物中
**不内置 Oracle 容器编排**。客户选用 oracle provider 时，使用**客户自管的 Oracle 实例**
（19c+，客户自行负责安装、授权、HA 与备份），应用侧只做连接。

## 激活方式（指向客户自管实例）

```
DATABASE_PROVIDER=oracle
DB_HOST=<客户 Oracle 实例地址>
DB_PORT=1521            # Oracle 默认监听端口（客户实例为准，不占用项目端口段）
DB_USER / DB_PASSWORD
DB_NAME=<service name 或 SID>
DB_POOL_SIZE / DB_SSL_MODE
```

## 已知限制（B 档声明）

- **未经真实实例验证**：本 provider 适配器按 B 档交付——实现 + mock / 录制回放单测，
  未在真实 Oracle 实例上跑过集成测试；首个选用 Oracle 的客户环境中补验并回填本节
- 如后续取得授权实例或使用 `gvenzl/oracle-free` 容器，可升级为 A 档（真实容器集成测试）
- 适配器 PENDING（见项目 `.agent.md` Service 表），首个交付 tag 前补齐
