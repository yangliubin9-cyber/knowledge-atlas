"""可观测性：X-Request-Id 中间件 + Prometheus 指标（铁律五）。

- 纯 ASGI 中间件（不用 BaseHTTPMiddleware，避免干扰 SSE 流式响应）。
- 生成/透传 X-Request-Id，响应头回传；日志 trace_id 与其同源。
"""
from __future__ import annotations

import time
import uuid
from contextvars import ContextVar

import structlog
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)


def render_metrics() -> tuple[bytes, str]:
    """返回 Prometheus 文本与 content-type。"""
    return generate_latest(), CONTENT_TYPE_LATEST


class RequestContextMiddleware:
    """生成/透传 X-Request-Id、记录 JSON 请求日志、更新 Prometheus 指标。"""

    def __init__(self, app):
        self.app = app
        self._logger = structlog.get_logger("http")

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        incoming = ""
        for key, value in scope.get("headers", []):
            if key == b"x-request-id":
                incoming = value.decode("latin-1").strip()
                break
        request_id = incoming or uuid.uuid4().hex

        token = request_id_ctx.set(request_id)
        structlog.contextvars.bind_contextvars(trace_id=request_id)
        # 供异常处理器读取（Request.state.request_id）
        scope.setdefault("state", {})["request_id"] = request_id

        status_holder = {"status": 500}

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                status_holder["status"] = message["status"]
                headers = message.setdefault("headers", [])
                # 错误处理器可能已写入 X-Request-Id，避免重复
                if not any(key.lower() == b"x-request-id" for key, _ in headers):
                    headers.append((b"x-request-id", request_id.encode("latin-1")))
            await send(message)

        start = time.perf_counter()
        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            latency_ms = (time.perf_counter() - start) * 1000.0
            method = scope.get("method", "-")
            raw_path = scope.get("path", "-")
            route = scope.get("route")
            path_template = getattr(route, "path", None) or raw_path
            status_code = status_holder["status"]

            HTTP_REQUESTS_TOTAL.labels(method=method, path=path_template, status=str(status_code)).inc()
            HTTP_REQUEST_DURATION_SECONDS.labels(method=method, path=path_template).observe(latency_ms / 1000.0)

            self._logger.info(
                "http_request",
                trace_id=request_id,
                method=method,
                path=raw_path,
                status_code=status_code,
                latency_ms=round(latency_ms, 2),
            )
            structlog.contextvars.unbind_contextvars("trace_id")
            request_id_ctx.reset(token)
