# 03 — 配置

> TODO(bootstrap)：与 .env.example / values.example.yaml 同步逐项定稿。

## 提纲

1. 必填字段（红线）：`IMAGE_TAG`、`DB_PASSWORD`、`CACHE_PASSWORD`、`APP_SECRET_KEY`
2. 可调字段：端口段（FRONTEND_PORT/BACKEND_PORT 等）、LOG_LEVEL、各 `<分类>_PROVIDER` 切换、上传限制
3. Provider 切换：DATABASE_PROVIDER / OBJECT_STORAGE_PROVIDER / VECTOR_DB_PROVIDER / CACHE_PROVIDER（各 provider 字段见 services/<分类>/<provider>/README）
4. 跨交付模式字段映射：ENV ⇄ helm values ⇄ GitLab CI variables（同名对应表）
5. 变更生效方式：多数字段重启生效（`docker compose up -d`）；热重载范围见运维手册 configuration.md
6. LLM 供应商配置：**不走环境变量**，部署后在前端"供应商"页配置（库内加密存储）
