# API 文档索引

> TODO(bootstrap)：openapi.json 待后端接口落地后由 CI 生成并提交；本页骨架先行。

## 提纲

- **OpenAPI**：`docs/api/openapi.json` —— **由代码生成（FastAPI 自动导出），禁止手写**；
  本目录暂无该文件属预期状态，CI `api_docs_sync` job 会在后端接口就绪后生成并做同步校验（不一致阻断）
- **运行时入口**：`/api/openapi.json`（OpenAPI JSON）、`/api/docs`（Swagger UI）——后端 17001 端口
- **API 风格**：REST + JSON，前缀 `/api/v1`（契约见 ADR-0000002）
- **错误码注册表**：[error-codes.md](error-codes.md)（统一错误响应 envelope + 错误码表）
- **版本策略**：URL 路径版本（v1）；破坏性变更需新版本号 + CHANGELOG 记录
- **鉴权**：无（个人使用，无登录鉴权——见 ADR-0000003）
