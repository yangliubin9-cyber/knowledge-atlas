# services/database — 数据库分类（knowledge-atlas）

本目录只放部署配置 / compose 片段 / 初始化脚本，**禁止业务代码**（适配器代码在 `backend/app/services/database/`）。

## 选型

- **默认激活 provider：postgres**（本项目演示与开发环境均用 postgres）
- 铁律二：启用本分类即须实现全部 4 个 provider 适配器，客户部署时通过 `DATABASE_PROVIDER` 切换：

| Provider | 档位 | 状态 | 目录 |
|----------|------|------|------|
| postgres | A（容器化集成测试） | 默认激活 | [postgres/](postgres/) |
| mysql | A（容器化集成测试） | PENDING（适配器补齐中） | [mysql/](mysql/) |
| tidb | A（容器化集成测试） | PENDING | [tidb/](tidb/) |
| oracle | B（无授权镜像时；客户自管实例） | PENDING | [oracle/](oracle/) |

## 统一连接字段（三交付模式字段名一致）

```
DATABASE_PROVIDER=postgres | mysql | oracle | tidb
DB_HOST=          # compose 内为服务名；客户自管实例时为其地址
DB_PORT=          # 项目端口段 +2 = 17002（容器内为各引擎原生端口）
DB_USER=
DB_PASSWORD=      # SECRET
DB_NAME=
DB_POOL_SIZE=10
DB_SSL_MODE=prefer
```

## 约定

- 同一时刻只激活一个 provider；自托管 provider 的宿主机端口统一映射到 **17002**（端口段 +2）
- 数据卷：具名卷 `knowledge-atlas_<service>_data`；本地 bind 数据目录 `services/database/<provider>/data/` 已被 `.gitignore` 排除
- 本项目独占实例，不与其他项目共用（铁律一）
- migration 由 Alembic 管理（`backend/alembic/`），方言差异在适配器层吸收
