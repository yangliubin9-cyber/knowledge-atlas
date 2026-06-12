# 02 — 安装

> TODO(bootstrap)：必须在干净环境演练后用实测命令回填定稿（documentation-baseline §9.5）。

## 提纲

1. compose 模式：解压 deploy-bundle → `cp .env.example .env` 填参 → `docker compose up -d`
2. Helm 模式：`helm install knowledge-atlas ./helm -f values.example.yaml`（镜像先推客户 registry）
3. GitLab 模式：导入仓库 → 配置 CI variables（见运维手册 ci-variables.md）→ 触发部署流水线
4. 镜像加载：在线拉取 `registry.example.com/knowledge-atlas-{backend,frontend}:<tag>`；离线 `images/load-images.sh`
5. 首次启动 migration：backend 启动自动执行 alembic（或手动 `docker compose run --rm backend alembic upgrade head`）
6. 账号初始化：**无**——本产品单用户、无登录鉴权，启动即用（先到"供应商"页配置 LLM API Key）
7. 安装验证：`curl http://<host>:17001/healthz/ready` + 浏览器打开 `http://<host>:17000`
