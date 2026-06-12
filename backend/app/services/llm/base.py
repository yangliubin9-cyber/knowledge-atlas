"""LLM 客户端统一接口（业务模块，不属于五大 Service 分类）。

业务代码只调本接口；具体 HTTP 协议实现见 openai_compatible.py / anthropic_client.py。
外部调用必须有 timeout（默认 60s）。

本模块同时收纳两个客户端共享的实现：
- get_shared_client()：模块级懒建共享 httpx.AsyncClient（连接复用；headers/base_url
  每请求显式传），main.py lifespan shutdown 时调用 aclose_shared_client()。
- raise_for_status() / iter_sse_data()：HTTP 错误包装与 SSE data: 行解析。
"""
from __future__ import annotations

import json
from abc import ABC, abstractmethod
from typing import AsyncIterator

import httpx

from app.constants import LLM_CONNECT_TIMEOUT_SECONDS, LLM_TIMEOUT_SECONDS

_shared_client: httpx.AsyncClient | None = None


def get_shared_client() -> httpx.AsyncClient:
    """模块级共享 AsyncClient（懒建）；超时可由调用方按请求覆盖。"""
    global _shared_client
    if _shared_client is None or _shared_client.is_closed:
        _shared_client = httpx.AsyncClient(
            timeout=httpx.Timeout(LLM_TIMEOUT_SECONDS, connect=LLM_CONNECT_TIMEOUT_SECONDS)
        )
    return _shared_client


async def aclose_shared_client() -> None:
    """关闭共享 AsyncClient（应用 shutdown 时调用）。"""
    global _shared_client
    if _shared_client is not None:
        await _shared_client.aclose()
        _shared_client = None


def raise_for_status(resp: httpx.Response, body_limit: int = 300) -> None:
    """HTTP >= 400 时抛 RuntimeError（带截断响应体）。流式响应须先 await resp.aread()。"""
    if resp.status_code >= 400:
        raise RuntimeError(f"LLM HTTP {resp.status_code}: {resp.text[:body_limit]}")


async def iter_sse_data(resp: httpx.Response) -> AsyncIterator[dict]:
    """解析 SSE 流的 `data:` 行并 yield JSON 对象；[DONE] 终止，非 JSON 行跳过。"""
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
        yield obj


class LLMClient(ABC):
    # 是否支持 embedding 能力（anthropic 协议无 embeddings 端点）
    supports_embedding: bool = True

    @abstractmethod
    async def chat_stream(self, messages: list[dict], model: str) -> AsyncIterator[str]:
        """流式对话，yield 文本增量。"""

    @abstractmethod
    async def chat(self, messages: list[dict], model: str) -> str:
        """非流式对话，返回完整回答。"""

    @abstractmethod
    async def embed(self, texts: list[str], model: str) -> list[list[float]]:
        """文本向量化。"""

    @abstractmethod
    async def list_models(self) -> list[str]:
        """列出可用模型 ID。"""

    async def test_connection(self, model: str | None) -> None:
        """连通性测试，失败抛异常。默认实现：无 model 时取首个可用模型后 chat ping。"""
        if not model:
            models = await self.list_models()
            if not models:
                raise RuntimeError("no models available on this endpoint")
            model = models[0]
        await self.chat([{"role": "user", "content": "ping"}], model)
