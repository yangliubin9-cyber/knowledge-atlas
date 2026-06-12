# ADR-0000001: 技术栈选型 — Python/FastAPI 后端 + React/TypeScript 前端

## Status

Accepted（2026-06-12）

## Context

knowledge-atlas 是 LLM 维护的个人知识库（ingest / query / lint 三操作），核心工作负载是
LLM API 编排、文档解析、向量检索——典型 IO 密集 + AI 生态依赖重的场景。前端需要实现
Atlas 风格聊天界面（流式输出、wiki 浏览、供应商管理）。同时铁律二要求为 4 个启用分类
实现 20+ 个 provider 适配器，需要类型友好、异步成熟的后端语言。

## Decision

- 后端：Python 3.12 + FastAPI + SQLAlchemy 2（async）+ Alembic + Pydantic v2，包管理 uv（uv.lock 提交）
- 前端：React 18 + TypeScript（strict）+ Vite 5 + Tailwind CSS + shadcn/ui 复制件 + TanStack Query v5 + React Router v6
- 前端包管理 npm（package-lock 提交）；HTTP：后端 httpx、前端 fetch 封装（统一注入 X-Request-Id）
- 测试：后端 pytest（+testcontainers），前端 Vitest + RTL

## Consequences

- 正面：Python AI 生态（文档解析 / embedding / LLM SDK）最全；FastAPI 自动 OpenAPI 满足铁律六 CI 同步校验；
  async 栈适配 IO 密集；shadcn 复制件无运行时依赖、可自由定制 Atlas teal 主题
- 负面：Python 适配器层在 CPU 密集解析场景性能有限（可接受，个人使用规模）；
  双语言栈维护两套 lint / 测试链
- 中性：uv 较新，但锁文件确定性好；团队（个人）对两栈均熟悉

## Alternatives Considered

- **Node.js 全栈（NestJS）**：单语言栈，但 AI / 文档解析生态弱于 Python，放弃
- **Go 后端**：性能好，但 LLM 编排与解析库生态不足、开发速度慢，放弃
- **Next.js（SSR）**：个人工具无 SEO 需求，SPA + Vite 更简单；放弃 SSR
- **Vue 3**：能力等价，选 React 因 shadcn/ui 与 Atlas 风格参考实现生态更顺手
