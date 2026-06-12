"""LLM 客户端工厂与供应商类型探测入口。"""
from __future__ import annotations

from app.constants import PROVIDER_TYPE_ANTHROPIC, PROVIDER_TYPE_OPENAI_COMPATIBLE
from app.services.llm.base import LLMClient
from app.services.llm.detect import detect_provider_type


def create_llm_client(provider_type: str, base_url: str | None, api_key: str | None) -> LLMClient:
    provider_type = (provider_type or "").strip().lower()
    if provider_type == PROVIDER_TYPE_OPENAI_COMPATIBLE:
        from app.services.llm.openai_compatible import OpenAICompatibleClient

        return OpenAICompatibleClient(base_url=base_url or "", api_key=api_key)
    if provider_type == PROVIDER_TYPE_ANTHROPIC:
        from app.services.llm.anthropic_client import AnthropicClient

        return AnthropicClient(base_url=base_url, api_key=api_key)
    raise ValueError(f"unsupported llm provider type: {provider_type!r}")


__all__ = ["LLMClient", "create_llm_client", "detect_provider_type"]
