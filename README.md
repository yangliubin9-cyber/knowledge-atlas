# knowledge-atlas

LLM 维护的个人知识库（Karpathy LLM-Wiki 模式）：把原始文档 ingest 成结构化 wiki 页面，基于知识库做对话问答（query），并由 LLM 周期巡检知识库一致性（lint）。给个人使用，单用户、无登录鉴权。

## 状态徽章

![build](https://img.shields.io/badge/build-bootstrap-lightgrey) ![coverage](https://img.shields.io/badge/coverage-n%2Fa-lightgrey) ![image](https://img.shields.io/badge/image-unreleased-lightgrey) ![license](https://img.shields.io/badge/license-Proprietary-red)

> TODO(bootstrap)：接入 GitLab CI 后替换为真实徽章（pipeline / coverage / 最新镜像 tag）。

## 技术栈

| 层 | 选型 |
|----|------|
| 前端 | React 18 + TypeScript (strict) + Vite 5 + Tailwind CSS + shadcn/ui 复制件 + TanStack Query v5（Atlas 风格 UI，主色 teal #0D9488） |
| 后端 | Python 3.12 + FastAPI + SQLAlchemy 2 (async) + Alembic + Pydantic v2，包管理 uv |
| Database | postgres（默认）/ mysql / oracle / tidb，`DATABASE_PROVIDER` 切换 |
| Object Storage | local（filesystem/minio 双模，默认 filesystem）+ 7 个云商 provider，`OBJECT_STORAGE_PROVIDER` 切换 |
| Vector DB | qdrant（默认）+ 9 个 provider，`VECTOR_DB_PROVIDER` 切换 |
| Cache | redis，`CACHE_PROVIDER=redis` |
| 镜像 | `registry.example.com/knowledge-atlas-backend` / `knowledge-atlas-frontend` |

## 快速启动（开发）

本地开发不使用 compose / Helm / GitLab 交付物（那些是客户交付形态），按以下三步：

```bash
# 1. 本地依赖服务（postgres 17002 / redis 17003 / minio 17005-17006 / qdrant 17007）
docker compose -f docker-compose.dev.yml up -d

# 2. 后端（http://localhost:17001）
cd backend && uv sync && uv run uvicorn app.main:app --reload --port 17001

# 3. 前端（http://localhost:17000，/api 代理到 17001）
cd frontend && npm install && npm run dev
```

### 端口表（项目端口段 17000-17009）

| 偏移 | 用途 | 端口 |
|------|------|------|
| +0 | frontend | 17000 |
| +1 | backend | 17001 |
| +2 | postgres | 17002 |
| +3 | redis | 17003 |
| +5 / +6 | minio API / Console | 17005 / 17006 |
| +7 | qdrant HTTP | 17007 |
| +8 | metrics | 17008 |
| +9 | 预留（qdrant gRPC） | - |

## 项目结构

```
knowledge-atlas/
├── backend/            # FastAPI 应用（适配器在 backend/app/services/）
├── frontend/           # React SPA（Atlas 风格 UI）
├── services/           # 启用分类的部署配置 / compose 片段 / 初始化脚本（非业务代码）
├── docs/               # api / operations / customer / architecture 四套文档
├── deploy/             # upgrade.sh / rollback.sh / backup.sh（vendored）
├── scripts/            # make-bundle.sh / vendor-check-upstream.sh（vendored）
├── helm/               # Helm Chart（铁律三交付物）
├── tests/              # unit / integration / providers
├── docker-compose*.yml # compose 交付物 + dev/test 依赖
└── .gitlab-ci.yml      # GitLab 交付物
```

## 必备配置

关键环境变量（完整清单与逐项说明见 [.env.example](.env.example) 和 [docs/operations/configuration.md](docs/operations/configuration.md)）：

- `IMAGE_REGISTRY` / `IMAGE_TAG`：镜像仓库与部署版本（tag 必填，禁 latest）
- `DATABASE_PROVIDER` + `DB_HOST/DB_PORT/DB_USER/DB_PASSWORD/DB_NAME/DB_POOL_SIZE/DB_SSL_MODE`
- `CACHE_PROVIDER` + `CACHE_HOST/CACHE_PORT/CACHE_PASSWORD`
- `OBJECT_STORAGE_PROVIDER`（默认 local + `OBJECT_STORAGE_LOCAL_MODE=filesystem`）
- `VECTOR_DB_PROVIDER`（默认 qdrant）
- `APP_SECRET_KEY`：LLM 供应商 API Key 的静态加密密钥（SECRET）

## 交付物清单（部署三模式）

| 模式 | 形态 | 客户场景 |
|------|------|----------|
| docker-compose | `docker-compose.yml` + `docker-compose.prod.yml` + `.env` 模板 | 单机 / 无 K8s |
| GitLab | `.gitlab-ci.yml` 流水线 | 客户自托管 GitLab |
| Helm | `helm/` Chart + values | 客户用 Kubernetes |

一键交付包：`bash scripts/make-bundle.sh <tag>` 生成 `deploy-bundle/`。安装与运维步骤见 [docs/customer/](docs/customer/README.md)。

## PII / 合规声明

本项目为个人使用知识库，**不收集 PII**；知识库内容为用户自有文档。LLM 供应商 API Key 按敏感配置处理（静态加密 + 脱敏回显）。跨境部署默认禁止。详见 [docs/operations/data-protection.md](docs/operations/data-protection.md)。

## License

Proprietary（私有软件，保留所有权利）——见 [LICENSE](LICENSE)。

## 维护者 / 联系方式

- 维护者：Yang（个人项目）
- 问题反馈：项目 GitLab Issue tracker

## 变更日志

见 [CHANGELOG.md](CHANGELOG.md)（Keep a Changelog 格式，发布以 git tag 为准）。

## 文档导航

| 想了解 | 看哪里 |
|--------|--------|
| API 怎么调 | [docs/api/](docs/api/README.md)（OpenAPI + 错误码注册表） |
| 怎么部署 / 运维 | [docs/operations/](docs/operations/deployment.md)（11 篇运维手册） |
| 客户安装手册 | [docs/customer/](docs/customer/README.md)（9 节交付手册） |
| 架构与决策 | [docs/architecture/](docs/architecture/README.md)（组件图 / 数据流 / 6 篇 ADR） |
| vendored 文件 | [VENDOR.md](VENDOR.md) |
