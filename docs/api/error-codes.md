# 错误码注册表

> TODO(bootstrap)：随接口开发逐行补全（HTTP 状态 / 触发条件 / 处理建议）；新增错误码必须先登记本表再使用。

统一错误响应格式：`{"error": {"code": "<CODE>", "message": "...", "request_id": "..."}}`

## 已登记错误码

| Code | HTTP | 含义 | 触发条件 | 客户端处理建议 |
|------|------|------|----------|----------------|
| `VALIDATION_ERROR` | 422 | 请求参数校验失败 | Pydantic 校验不通过 | 按 message 修正参数 |
| `INTERNAL_ERROR` | 500 | 未分类服务端错误 | 未捕获异常兜底 | 携 request_id 排查日志 |
| `PROVIDER_NOT_FOUND` | 404 | LLM 供应商不存在 | 操作的 provider id 无记录 | 刷新供应商列表 |
| `PROVIDER_TEST_FAILED` | 502 | LLM 供应商连通性测试失败 | 测试调用上游报错 / 超时 | 检查 API Key / endpoint |
| `PROVIDER_TYPE_DETECT_FAILED` | 400 | LLM 供应商类型自动探测失败 | 创建/更新供应商时 OpenAI 兼容与 Anthropic 两种探测均失败（details 带各自失败摘要） | 检查 Base URL 与 API Key 后重试，或显式传具体 type |
| `SOURCE_NOT_FOUND` | 404 | 原始文档不存在 | source id 无记录 | 刷新文档列表 |
| `INGEST_FAILED` | 500 | 文档 ingest 流程失败 | 解析 / 分块 / 嵌入 / 整合任一步失败 | 查看 ingest 任务详情重试 |
| `CHAT_NO_PROVIDER` | 409 | 无可用 LLM 供应商 | 发起对话时无已配置且启用的供应商 | 先到"供应商"页配置 |

> 待登记（开发循环补充）：WIKI_PAGE_NOT_FOUND / UPLOAD_TOO_LARGE / UNSUPPORTED_FILE_TYPE / LINT_IN_PROGRESS 等。
