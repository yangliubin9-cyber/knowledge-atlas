"""OpenAI 兼容协议客户端（httpx 直连 {base_url}/chat/completions 与 /embeddings）。

支持 OpenAI / DeepSeek / MiniMax / Moonshot / Ollama 等所有 OpenAI 兼容端点，SSE 解析。
"""
from __future__ import annotations

import json
from typing import AsyncIterator

import httpx

from app.constants import LLM_TIMEOUT_SECONDS
from app.services.llm.base import LLMClient


class OpenAICompatibleClient(LLMClient):
    def __init__(self, base_url: str, api_key: str | None = None, timeout: float = LLM_TIMEOUT_SECONDS):
        if not base_url:
            raise ValueError("openai-compatible provider requires base_url")
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key or ""
        self._timeout = httpx.Timeout(timeout, connect=10.0)

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        return headers

    @staticmethod
    def _raise_for_status(resp: httpx.Response, body: str) -> None:
        if resp.status_code >= 400:
            raise RuntimeError(f"LLM HTTP {resp.status_code}: {body[:300]}")

    async def chat_stream(self, messages: list[dict], model: str) -> AsyncIterator[str]:
        payload = {"model": model, "messages": messages, "stream": True}
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            async with client.stream(
                "POST", f"{self._base_url}/chat/completions", json=payload, headers=self._headers()
            ) as resp:
                if resp.status_code >= 400:
                    body = (await resp.aread()).decode("utf-8", errors="replace")
                    raise RuntimeError(f"LLM HTTP {resp.status_code}: {body[:300]}")
                async for line in resp.aiter_lines():
                    line = line.strip()
                    if not line.startswith("data:"):
                        continue
                    data = line[len("data:"):].strip()
                    if data == "[DONE]":
                        break
                    try:
                        obj = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    choices = obj.get("choices") or []
                    if not choices:
                        continue
                    delta = (choices[0].get("delta") or {}).get("content")
                    if delta:
                        yield delta

    async def chat(self, messages: list[dict], model: str) -> str:
        payload = {"model": model, "messages": messages, "stream": False}
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(
                f"{self._base_url}/chat/completions", json=payload, headers=self._headers()
            )
            self._raise_for_status(resp, resp.text)
            obj = resp.json()
            choices = obj.get("choices") or []
            if not choices:
                raise RuntimeError("LLM response has no choices")
            return (choices[0].get("message") or {}).get("content") or ""

    async def embed(self, texts: list[str], model: str) -> list[list[float]]:
        payload = {"model": model, "input": texts}
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(f"{self._base_url}/embeddings", json=payload, headers=self._headers())
            self._raise_for_status(resp, resp.text)
            data = resp.json().get("data") or []
            data.sort(key=lambda item: item.get("index", 0))
            return [item["embedding"] for item in data]

    async def list_models(self) -> list[str]:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.get(f"{self._base_url}/models", headers=self._headers())
            self._raise_for_status(resp, resp.text)
            data = resp.json().get("data") or []
            return [item["id"] for item in data if item.get("id")]

    async def test_connection(self, model: str | None) -> None:
        if not model:
            models = await self.list_models()
            if not models:
                raise RuntimeError("no models available on this endpoint")
            model = models[0]
        await self.chat([{"role": "user", "content": "ping"}], model)
