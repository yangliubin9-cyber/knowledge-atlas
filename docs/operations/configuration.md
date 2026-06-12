# 配置项手册（铁律七衔接）

> TODO(bootstrap)：与 `.env.example` 一一对应逐项补全（含义/必填/默认/可选值/变更影响/关联字段）。

## 提纲

1. 字段总表骨架：镜像（IMAGE_REGISTRY/IMAGE_TAG）/ 基本（ENV/LOG_LEVEL/TZ）/ 端口（FRONTEND_PORT/BACKEND_PORT）
2. Database：DATABASE_PROVIDER + DB_HOST/DB_PORT/DB_USER/DB_PASSWORD/DB_NAME/DB_POOL_SIZE/DB_SSL_MODE
3. Cache：CACHE_PROVIDER + CACHE_HOST/CACHE_PORT/CACHE_PASSWORD
4. Object Storage / Vector DB：OBJECT_STORAGE_*、VECTOR_DB_*、EMBEDDING_DIM（见 services/ 各分类 README）
5. 安全：APP_SECRET_KEY（LLM API Key 静态加密）
6. 跨交付模式映射表：ENV ⇄ helm values camelCase ⇄ GitLab CI variables 同名
7. 变更生效方式：重启范围 / 热重载范围（铁律七）
