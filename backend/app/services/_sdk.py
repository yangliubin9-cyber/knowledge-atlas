"""provider 适配器共享工具：SDK 懒加载 + 同步 SDK 线程池封装。

各适配器此前逐字复制的 `_require` / `_run` 统一收敛到本模块：
- require()：importlib 懒加载，缺包抛 RuntimeError 并带 pip 安装提示。
- SyncSDKMixin：同步 SDK 调用统一走 asyncio.to_thread，异常包装为 RuntimeError。
"""
from __future__ import annotations

import asyncio
import importlib
from typing import Any, Callable, TypeVar

_T = TypeVar("_T")


def require(module: str, pip_package: str, provider: str) -> Any:
    """懒加载 SDK；未安装时给出清晰的缺包错误。"""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        raise RuntimeError(
            f"缺少 Python 包 '{module}'（{provider} provider 需要）。"
            f"请安装：pip install {pip_package}"
        ) from exc


class SyncSDKMixin:
    """同步 SDK 适配器混入：依赖子类 `_PROVIDER` 属性。"""

    _PROVIDER: str = "provider"

    async def _run(self, fn: Callable[[], _T], op: str) -> _T:
        """同步 SDK 调用统一走线程池，并把 SDK 异常包装为 RuntimeError。"""
        try:
            return await asyncio.to_thread(fn)
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(f"{self._PROVIDER} {op} 失败：{exc}") from exc
