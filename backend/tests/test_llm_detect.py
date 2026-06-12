"""detect_provider_type 单测（httpx.MockTransport 模拟上游 models 端点）。"""
from __future__ import annotations

import httpx
import pytest

from app import constants
from app.core.errors import AppError
from app.services.llm import detect as detect_mod
from app.services.llm.detect import detect_provider_type


def _patch_transport(monkeypatch, handler) -> None:
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    monkeypatch.setattr(detect_mod, "get_shared_client", lambda: client)


async def test_detect_openai_compatible(monkeypatch):
    """OpenAI 兼容探测 2xx → openai-compatible（Bearer 鉴权头、/models 端点）。"""

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/models"
        assert request.headers.get("Authorization") == "Bearer sk-test"
        return httpx.Response(200, json={"data": []})

    _patch_transport(monkeypatch, handler)
    detected = await detect_provider_type("https://api.example.com/v1", "sk-test")
    assert detected == constants.PROVIDER_TYPE_OPENAI_COMPATIBLE


async def test_detect_anthropic_fallback(monkeypatch):
    """OpenAI 探测失败 + Anthropic 探测 2xx → anthropic（x-api-key + anthropic-version）。"""

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/v1/models":
            assert request.headers.get("x-api-key") == "sk-ant-test"
            assert request.headers.get("anthropic-version")
            return httpx.Response(200, json={"data": []})
        return httpx.Response(404, json={"error": "not found"})

    _patch_transport(monkeypatch, handler)
    detected = await detect_provider_type("https://gateway.example.com", "sk-ant-test")
    assert detected == constants.PROVIDER_TYPE_ANTHROPIC


async def test_detect_both_fail_raises_app_error(monkeypatch):
    """两种探测均失败 → AppError 400 PROVIDER_TYPE_DETECT_FAILED，details 带双侧失败摘要。"""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "unauthorized"})

    _patch_transport(monkeypatch, handler)
    with pytest.raises(AppError) as exc_info:
        await detect_provider_type("https://api.example.com/v1", "bad-key")
    err = exc_info.value
    assert err.code == constants.PROVIDER_TYPE_DETECT_FAILED
    assert err.status_code == 400
    assert set(err.details) == {
        constants.PROVIDER_TYPE_OPENAI_COMPATIBLE,
        constants.PROVIDER_TYPE_ANTHROPIC,
    }


async def test_detect_anthropic_host_fast_path(monkeypatch):
    """host 含 anthropic 时优先走 Anthropic 探测（首个请求即 /v1/models）。"""
    paths: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        paths.append(request.url.path)
        return httpx.Response(200, json={"data": []})

    _patch_transport(monkeypatch, handler)
    detected = await detect_provider_type("https://api.anthropic.com", "sk-ant-test")
    assert detected == constants.PROVIDER_TYPE_ANTHROPIC
    assert paths == ["/v1/models"]
