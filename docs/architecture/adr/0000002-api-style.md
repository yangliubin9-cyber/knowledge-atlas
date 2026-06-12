# ADR-0000002: API 风格 — REST + JSON，前缀 /api/v1，统一错误码契约

## Status

Accepted（2026-06-12）

## Context

前后端分离的单产品 API，消费者只有自家前端（无第三方集成诉求）。需要满足铁律三
（三交付模式行为等价）与铁律六（OpenAPI 由代码生成 + CI 同步校验）。对话接口需要流式输出。

## Decision

- 风格：REST + JSON；资源化路由（/sources、/wiki-pages、/chat/sessions、/providers、/lint）
- 版本：URL 路径版本，统一前缀 `/api/v1`；破坏性变更升 v2 并在 CHANGELOG 标注
- 错误契约：统一 envelope `{"error": {"code", "message", "request_id"}}`；
  错误码先登记 `docs/api/error-codes.md` 再使用（VALIDATION_ERROR / INTERNAL_ERROR / PROVIDER_* / SOURCE_NOT_FOUND / INGEST_FAILED / CHAT_NO_PROVIDER 等）
- 流式：对话回答用 SSE（`text/event-stream`），其余接口普通 JSON
- 文档：FastAPI 自动生成 OpenAPI；运行时 `/api/openapi.json` + `/api/docs`；CI diff 校验 `docs/api/openapi.json`
- 请求追踪：前端统一注入 `X-Request-Id`，后端贯穿日志与错误响应

## Consequences

- 正面：REST + JSON 工具链最成熟；错误码注册表让前端可做确定性错误处理；OpenAPI 自动同步无手写漂移
- 负面：agentic query 的多步过程用 REST 表达不如 WebSocket 灵活——SSE 单向流足够当前需求，复杂交互留扩展点
- 中性：无第三方消费者，GraphQL 的灵活查询优势用不上

## Alternatives Considered

- **GraphQL**：单一前端消费者 + 资源结构简单，引入 schema/resolver 层得不偿失
- **gRPC**：浏览器直连需要 grpc-web 网关，私有化部署多一层组件，放弃
- **WebSocket 全双工对话**：当前只需服务端单向流，SSE 更简单且过反代友好；若未来加协作编辑再评估
