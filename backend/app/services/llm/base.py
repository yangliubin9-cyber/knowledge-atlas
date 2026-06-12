"""LLM 客户端统一接口（业务模块，不属于五大 Service 分类）。

业务代码只调本接口；具体 HTTP 协议实现见 openai_compatible.py / anthropic_client.py。
外部调用必须有 timeout（默认 60s）。
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator


class LLMClient(ABC):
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

    @abstractmethod
    async def test_connection(self, model: str | None) -> None:
        """连通性测试，失败抛异常。"""
