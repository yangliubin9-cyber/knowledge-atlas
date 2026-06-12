"""服务 provider 通用工厂：按 settings 字段用 importlib 懒加载适配器模块。

模块约定：app.services.<package>.<provider> 内必须有 `Adapter` 类；
provider 名中的 `-` 转 `_`（如 azure-blob -> azure_blob）。
"""
from __future__ import annotations

import importlib


def load_adapter(package: str, provider: str, setting_name: str):
    """加载 app.services.<package>.<provider> 模块并返回其 Adapter 类。"""
    provider = provider.strip().lower()
    module_name = f"app.services.{package}.{provider.replace('-', '_')}"
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        raise ValueError(f"unsupported {setting_name}: {provider!r} ({exc})") from exc
    adapter_cls = getattr(module, "Adapter", None)
    if adapter_cls is None:
        raise ValueError(f"{package} provider module {module_name} has no `Adapter` class")
    return adapter_cls


__all__ = ["load_adapter"]
