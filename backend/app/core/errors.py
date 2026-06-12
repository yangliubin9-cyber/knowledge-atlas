"""统一错误响应结构（HARD RULE）与全局异常处理器。

响应结构：
{"error": {"code": "<DOMAIN>_<REASON>", "message": "...", "request_id": "...", "details": {}}}
禁止返回堆栈。
"""
from __future__ import annotations

from typing import Any

import structlog
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import constants
from app.core.observability import request_id_ctx

logger = structlog.get_logger("errors")


class AppError(Exception):
    """业务异常：携带统一错误码与 HTTP 状态码。"""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: dict[str, Any] | None = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}


def ensure_found(obj, code: str, message: str):
    """obj 为 None 时抛 404 AppError，否则原样返回（"查不到抛 404" 共享样板）。"""
    if obj is None:
        raise AppError(code, message, status.HTTP_404_NOT_FOUND)
    return obj


def _request_id(request: Request) -> str:
    rid = None
    try:
        rid = getattr(request.state, "request_id", None)
    except Exception:
        rid = None
    return rid or request_id_ctx.get() or "-"


def error_response(
    request: Request,
    code: str,
    message: str,
    status_code: int,
    details: dict[str, Any] | None = None,
) -> JSONResponse:
    rid = _request_id(request)
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "request_id": rid,
                "details": details or {},
            }
        },
        headers={"X-Request-Id": rid},
    )


async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return error_response(request, exc.code, exc.message, exc.status_code, exc.details)


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = [
        {"loc": [str(x) for x in err.get("loc", [])], "msg": str(err.get("msg", "")), "type": str(err.get("type", ""))}
        for err in exc.errors()
    ]
    return error_response(
        request,
        constants.VALIDATION_ERROR,
        "request validation failed",
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        {"errors": errors},
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    code_map = {
        status.HTTP_404_NOT_FOUND: constants.NOT_FOUND,
        status.HTTP_405_METHOD_NOT_ALLOWED: constants.METHOD_NOT_ALLOWED,
    }
    code = code_map.get(exc.status_code, constants.HTTP_ERROR)
    message = exc.detail if isinstance(exc.detail, str) else "http error"
    return error_response(request, code, message, exc.status_code)


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # 完整堆栈只进日志，不进响应
    logger.exception("unhandled_exception", path=request.url.path)
    return error_response(
        request,
        constants.INTERNAL_ERROR,
        "internal server error",
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)
