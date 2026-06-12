"""Anthropic Messages API 客户端（httpx 直连 /v1/messages，流式 SSE）。"""
from __future__ import annotations

import json
from typing import AsyncIterator

import httpx

from app.constants import LLM_TIMEOUT_SECONDS
from app.services.llm.base import LLMClient

DEFAULT_BASE_URL = "https://api.anthropic.com"
ANTHROPIC_VERSION = "2023-06-01"
DEFAULT_MAX_TOKENS = 4096


class AnthropicClient(LLMClient):
    def __init__(self, base_url: str | None = None, api_key: str | None = None, timeout: float = LLM_TIMEOUT_SECONDS):
        self._base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self._api_key = api_key or ""
        self._timeout = httpx.Timeout(timeout, connect=10.0)

    def _headers(self) -> dict:
        return {
            "Content-Type": "application/json",
            "x-api-key": self._api_key,
            "anthropic-version": ANTHROPIC_VERSION,
        }

    @staticmethod
    def _split_messages(messages: list[dict]) -> tuple[str, list[dict]]:
        """system 角色消息提为 system 参数，其余转 user/assistant 序列。"""
        system_parts: list[str] = []
        converted: list[dict] = []
        for msg in messages:
            role = msg.get("role")
            content = msg.get("content") or ""
            if role == "system":
                system_parts.append(content)
            elif role in {"user", "assistant"}:
                converted.append({"role": role, "content": content})
        return "\n\n".join(system_parts), converted

    def _payload(self, messages: list[dict], model: str, stream: bool) -> dict:
        system, converted = self._split_messages(messages)
        payload = {
            "model": model,
            "max_tokens": DEFAULT_MAX_TOKENS,
            "messages": converted,
            "stream": stream,
        }
        if system:
            payload["system"] = system
        return payload

    async def chat_stream(self, messages: list[dict], model: str) -> AsyncIterator[str]:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            async with client.stream(
                "POST",
                f"{self._base_url}/v1/messages",
                json=self._payload(messages, model, stream=True),
                headers=self._headers(),
            ) as resp:
                if resp.status_code >= 400:
                    body = (await resp.aread()).decode("utf-8", errors="replace")
                    raise RuntimeError(f"LLM HTTP {resp.status_code}: {body[:300]}")
                async for line in resp.aiter_lines():
                    line = line.strip()
                    if not line.startswith("data:"):
                        continue
                    data = line[len("data:"):].strip()
                    try:
                        obj = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    event_type = obj.get("type")
                    if event_type == "content_block_delta":
                        delta = obj.get("delta") or {}
                        if delta.get("type") == "text_delta" and delta.get("text"):
                            yield delta["text"]
                    elif event_type == "error":
                        err = obj.get("error") or {}
                        raise RuntimeError(f"LLM stream error: {err.get('message', 'unknown')}")
                    elif event_type == "message_stop":
                        break

    async def chat(self, messages: list[dict], model: str) -> str:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(
                f"{self._base_url}/v1/messages",
                json=self._payload(messages, model, stream=False),
                headers=self._headers(),
            )
            if resp.status_code >= 400:
                raise RuntimeError(f"LLM HTTP {resp.status_code}: {resp.text[:300]}")
            blocks = resp.json().get("content") or []
            return "".join(b.get("text", "") for b in blocks if b.get("type") == "text")

    async def embed(self, texts: list[str], model: str) -> list[list[float]]:
        raise RuntimeError("anthropic provider does not support embeddings")

    async def list_models(self) -> list[str]:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.get(f"{self._base_url}/v1/models?limit=100", headers=self._headers())
            if resp.status_code >= 400:
                raise RuntimeError(f"LLM HTTP {resp.status_code}: {resp.text[:300]}")
            data = resp.json().get("data") or []
            return [item["id"] for item in data if item.get("id")]

    async def test_connection(self, model: str | None) -> None:
        if not model:
            models = await self.list_models()
            if not models:
                raise RuntimeError("no models available on this endpoint")
            model = models[0]
        await self.chat([{"role": "user", "content": "ping"}], model)
