"""OpenAI 兼容协议客户端（httpx 直连 {base_url}/chat/completions 与 /embeddings）。

支持 OpenAI / DeepSeek / MiniMax / Moonshot / Ollama 等所有 OpenAI 兼容端点，SSE 解析。
"""
from __future__ import annotations

from typing import AsyncIterator

import httpx

from app.constants import LLM_CONNECT_TIMEOUT_SECONDS, LLM_TIMEOUT_SECONDS
from app.services.llm.base import LLMClient, get_shared_client, iter_sse_data, raise_for_status


class OpenAICompatibleClient(LLMClient):
    supports_embedding = True

    def __init__(self, base_url: str, api_key: str | None = None, timeout: float = LLM_TIMEOUT_SECONDS):
        if not base_url:
            raise ValueError("openai-compatible provider requires base_url")
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key or ""
        self._timeout = httpx.Timeout(timeout, connect=LLM_CONNECT_TIMEOUT_SECONDS)

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        return headers

    async def chat_stream(self, messages: list[dict], model: str) -> AsyncIterator[str]:
        payload = {"model": model, "messages": messages, "stream": True}
        client = get_shared_client()
        async with client.stream(
            "POST",
            f"{self._base_url}/chat/completions",
            json=payload,
            headers=self._headers(),
            timeout=self._timeout,
        ) as resp:
            if resp.status_code >= 400:
                await resp.aread()
                raise_for_status(resp)
            async for obj in iter_sse_data(resp):
                choices = obj.get("choices") or []
                if not choices:
                    continue
                delta = (choices[0].get("delta") or {}).get("content")
                if delta:
                    yield delta

    async def chat(self, messages: list[dict], model: str) -> str:
        payload = {"model": model, "messages": messages, "stream": False}
        resp = await get_shared_client().post(
            f"{self._base_url}/chat/completions",
            json=payload,
            headers=self._headers(),
            timeout=self._timeout,
        )
        raise_for_status(resp)
        obj = resp.json()
        choices = obj.get("choices") or []
        if not choices:
            raise RuntimeError("LLM response has no choices")
        return (choices[0].get("message") or {}).get("content") or ""

    async def embed(self, texts: list[str], model: str) -> list[list[float]]:
        payload = {"model": model, "input": texts}
        resp = await get_shared_client().post(
            f"{self._base_url}/embeddings",
            json=payload,
            headers=self._headers(),
            timeout=self._timeout,
        )
        raise_for_status(resp)
        data = resp.json().get("data") or []
        data.sort(key=lambda item: item.get("index", 0))
        return [item["embedding"] for item in data]

    async def list_models(self) -> list[str]:
        resp = await get_shared_client().get(
            f"{self._base_url}/models", headers=self._headers(), timeout=self._timeout
        )
        raise_for_status(resp)
        data = resp.json().get("data") or []
        return [item["id"] for item in data if item.get("id")]
