"""core/security：Fernet 加解密 roundtrip 与 mask。"""
from __future__ import annotations

import pytest

from app.core.security import decrypt_secret, encrypt_secret, mask_secret

KEY = "unit-test-secret-key"


def test_encrypt_decrypt_roundtrip():
    token = encrypt_secret("sk-1234567890abcd", KEY)
    assert token != "sk-1234567890abcd"
    assert decrypt_secret(token, KEY) == "sk-1234567890abcd"


def test_empty_string_passthrough():
    assert encrypt_secret("", KEY) == ""
    assert decrypt_secret("", KEY) == ""


def test_decrypt_with_wrong_key_raises():
    token = encrypt_secret("secret-value", KEY)
    with pytest.raises(ValueError):
        decrypt_secret(token, "different-key")


def test_mask_secret():
    assert mask_secret("sk-1234567890abcd") == "sk-...abcd"
    assert mask_secret("short") == "***"
    assert mask_secret("") == ""
