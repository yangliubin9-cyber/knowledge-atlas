"""Settings 校验：必填 fail-fast、默认值、脱敏导出。"""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def _clean_env(monkeypatch):
    for key in ("ENV", "DB_PASSWORD", "APP_SECRET_KEY", "LOG_LEVEL"):
        monkeypatch.delenv(key, raising=False)


def test_required_secrets_fail_fast(monkeypatch):
    _clean_env(monkeypatch)
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_defaults(monkeypatch):
    _clean_env(monkeypatch)
    s = Settings(_env_file=None, DB_PASSWORD="x", APP_SECRET_KEY="y")
    assert s.ENV == "dev"
    assert s.BACKEND_PORT == 17001
    assert s.DB_PORT == 17002
    assert s.CACHE_PORT == 17003
    assert s.VECTOR_DB_PORT == 17007
    assert s.DATABASE_PROVIDER == "postgres"
    assert s.VECTOR_DB_COLLECTION_PREFIX == "knowledge_atlas"
    assert s.vector_chunks_collection == "knowledge_atlas_chunks"
    assert s.upload_allowed_extensions == ["pdf", "txt", "md", "docx"]
    assert s.upload_max_size_bytes == 100 * 1024 * 1024
    assert s.RETRIEVAL_TOP_K == 5


def test_invalid_enum_values_rejected(monkeypatch):
    _clean_env(monkeypatch)
    with pytest.raises(ValidationError):
        Settings(_env_file=None, DB_PASSWORD="x", APP_SECRET_KEY="y", ENV="weird")
    with pytest.raises(ValidationError):
        Settings(_env_file=None, DB_PASSWORD="x", APP_SECRET_KEY="y", OBJECT_STORAGE_LOCAL_MODE="ftp")
    with pytest.raises(ValidationError):
        Settings(_env_file=None, DB_PASSWORD="x", APP_SECRET_KEY="y", VECTOR_DISTANCE_METRIC="manhattan")


def test_safe_dump_masks_secrets(monkeypatch):
    _clean_env(monkeypatch)
    s = Settings(
        _env_file=None,
        DB_PASSWORD="super-secret",
        APP_SECRET_KEY="another-secret",
        CACHE_PASSWORD="redis-pass",
        VECTOR_DB_API_KEY="",
    )
    dump = s.safe_dump()
    assert dump["DB_PASSWORD"] == "***"
    assert dump["APP_SECRET_KEY"] == "***"
    assert dump["CACHE_PASSWORD"] == "***"
    assert dump["VECTOR_DB_API_KEY"] == ""  # 空密钥不伪装成已配置
    assert dump["DB_HOST"] == "localhost"
