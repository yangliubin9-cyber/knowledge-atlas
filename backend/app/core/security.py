"""密钥静态加密与脱敏（铁律八）。

- APP_SECRET_KEY 经 SHA-256 派生 Fernet key；llm_providers.api_key 静态加密存储。
- mask_secret：API 响应/日志只回显 `sk-...abcd`（尾 4 位）形式，禁回明文。
"""
from __future__ import annotations

import base64
import functools
import hashlib

from cryptography.fernet import Fernet, InvalidToken


@functools.lru_cache(maxsize=4)
def _fernet(secret_key: str) -> Fernet:
    digest = hashlib.sha256(secret_key.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_secret(plaintext: str, secret_key: str) -> str:
    """加密敏感字符串，返回 Fernet token（str）。空串原样返回。"""
    if not plaintext:
        return ""
    return _fernet(secret_key).encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt_secret(token: str, secret_key: str) -> str:
    """解密 Fernet token。空串原样返回；token 无效抛 ValueError。"""
    if not token:
        return ""
    try:
        return _fernet(secret_key).decrypt(token.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("invalid encrypted token (APP_SECRET_KEY mismatch?)") from exc


def mask_secret(secret: str) -> str:
    """脱敏：`sk-1234567890abcd` -> `sk-...abcd`；短串 -> `***`；空串 -> ``。"""
    if not secret:
        return ""
    if len(secret) <= 8:
        return "***"
    return f"{secret[:3]}...{secret[-4:]}"
