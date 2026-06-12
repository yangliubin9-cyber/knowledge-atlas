"""LLM 供应商类型自动探测（openai-compatible / anthropic）。

按两个客户端各自的 models 端点做轻量 GET 探测：
- OpenAI 兼容：GET {base_url}/models，Authorization: Bearer（同 OpenAICompatibleClient.list_models）
- Anthropic：GET {base_url}/v1/models，x-api-key + anthropic-version（同 AnthropicClient.list_models）

URL host 含 "anthropic" 时优先探测 Anthropic（快路径）。
两种探测均失败时抛 AppError 400（PROVIDER_TYPE_DETECT_FAILED），details 带各自失败摘要。
"""
from __future__ import annotations

from collections.abc import Awaitable, Callable

import httpx
from fastapi import status

from app import constants
from app.core.errors import AppError
from app.services.llm.anthropic_client import ANTHROPIC_VERSION, DEFAULT_BASE_URL
from app.services.llm.base import get_shared_client

_DETECT_TIMEOUT = httpx.Timeout(constants.PROVIDER_DETECT_TIMEOUT_SECONDS)


async def _probe(url: str, headers: dict) -> str | None:
    """GET 探测；2xx 返回 None（成功），否则返回失败摘要。"""
    try:
        resp = await get_shared_client().get(url, headers=headers, timeout=_DETECT_TIMEOUT)
    except Exception as exc:  # 连接失败 / 超时 / URL 非法等
        return f"{type(exc).__name__}: {str(exc)[:200]}"
    if 200 <= resp.status_code < 300:
        return None
    return f"HTTP {resp.status_code}: {resp.text[:200]}"


async def _probe_openai_compatible(base_url: str, api_key: str) -> str | None:
    if not base_url:
        return "base_url 为空，OpenAI 兼容探测要求填写 Base URL"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    return await _probe(f"{base_url.rstrip('/')}/models", headers)


async def _probe_anthropic(base_url: str, api_key: str) -> str | None:
    base = (base_url or DEFAULT_BASE_URL).rstrip("/")
    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": ANTHROPIC_VERSION,
    }
    return await _probe(f"{base}/v1/models?limit=1", headers)


async def detect_provider_type(base_url: str, api_key: str) -> str:
    """探测供应商实际类型，返回 'openai-compatible' 或 'anthropic'。

    默认先按 OpenAI 兼容方式探测，失败再按 Anthropic 方式；
    host 含 "anthropic" 时调换顺序。两者均失败抛 AppError 400。
    """
    probes: list[tuple[str, Callable[[str, str], Awaitable[str | None]]]] = [
        (constants.PROVIDER_TYPE_OPENAI_COMPATIBLE, _probe_openai_compatible),
        (constants.PROVIDER_TYPE_ANTHROPIC, _probe_anthropic),
    ]
    try:
        host = httpx.URL(base_url).host if base_url else ""
    except Exception:
        host = ""
    if "anthropic" in host.lower():
        probes.reverse()

    failures: dict[str, str] = {}
    for provider_type, probe in probes:
        summary = await probe(base_url, api_key)
        if summary is None:
            return provider_type
        failures[provider_type] = summary

    raise AppError(
        constants.PROVIDER_TYPE_DETECT_FAILED,
        "无法连通或无法识别供应商类型，请检查 Base URL 与 API Key",
        status.HTTP_400_BAD_REQUEST,
        details=failures,
    )
