"""单一 Settings 配置对象（pydantic-settings）。

- 读取环境变量与 .env；启动期类型/必填校验 fail-fast。
- SECRET 字段通过 safe_dump() 脱敏为 *** 后打印。
"""
from __future__ import annotations

from functools import lru_cache

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.constants import VECTOR_CHUNKS_COLLECTION_SUFFIX

# 脱敏字段清单（铁律七：启动打印生效配置时密码/key 必须脱敏）
SECRET_FIELDS = frozenset(
    {
        "DB_PASSWORD",
        "CACHE_PASSWORD",
        "VECTOR_DB_API_KEY",
        "OBJECT_STORAGE_ACCESS_KEY",
        "OBJECT_STORAGE_SECRET_KEY",
        "APP_SECRET_KEY",
    }
)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- 运行环境 ----
    ENV: str = "dev"
    LOG_LEVEL: str = "INFO"
    TZ: str = "UTC"
    BACKEND_PORT: int = 17001

    # ---- Database ----
    DATABASE_PROVIDER: str = "postgres"
    DB_HOST: str = "localhost"
    DB_PORT: int = 17002
    DB_USER: str = "knowledge-atlas"
    DB_PASSWORD: str  # 必填 SECRET
    DB_NAME: str = "knowledge-atlas"
    DB_POOL_SIZE: int = 10
    DB_SSL_MODE: str = "prefer"

    # ---- Cache ----
    CACHE_PROVIDER: str = "redis"
    CACHE_HOST: str = "localhost"
    CACHE_PORT: int = 17003
    CACHE_PASSWORD: str = ""  # SECRET，默认空 = 无密码
    CACHE_DB: int = 0

    # ---- Vector DB ----
    VECTOR_DB_PROVIDER: str = "qdrant"
    VECTOR_DB_HOST: str = "localhost"
    VECTOR_DB_PORT: int = 17007
    VECTOR_DB_API_KEY: str = ""  # SECRET 可空
    VECTOR_DB_USE_TLS: bool = False  # 连接向量库是否走 TLS（https）
    VECTOR_DB_COLLECTION_PREFIX: str = "knowledge_atlas"
    EMBEDDING_DIM: int = 1536
    VECTOR_DISTANCE_METRIC: str = "cosine"

    # ---- Object Storage ----
    OBJECT_STORAGE_PROVIDER: str = "local"
    OBJECT_STORAGE_LOCAL_MODE: str = "filesystem"  # filesystem | minio
    OBJECT_STORAGE_LOCAL_PATH: str = "./data/storage"
    OBJECT_STORAGE_BUCKET: str = "knowledge-atlas-sources"
    OBJECT_STORAGE_ENDPOINT: str = ""
    OBJECT_STORAGE_ACCESS_KEY: str = ""  # SECRET 可空
    OBJECT_STORAGE_SECRET_KEY: str = ""  # SECRET 可空
    OBJECT_STORAGE_REGION: str = ""

    # ---- 应用 ----
    APP_SECRET_KEY: str  # 必填 SECRET，用于 Fernet 加密 LLM API Key
    UPLOAD_MAX_SIZE_MB: int = 100
    UPLOAD_ALLOWED_EXTENSIONS: str = "pdf,txt,md,docx"
    RETRIEVAL_TOP_K: int = 5
    CORS_ORIGINS: str = "http://localhost:17000,http://127.0.0.1:17000"  # 允许跨域来源（逗号分隔）

    # ---- 校验 ----
    @field_validator("ENV")
    @classmethod
    def _check_env(cls, v: str) -> str:
        v = v.strip().lower()
        if v not in {"dev", "test", "staging", "prod"}:
            raise ValueError("ENV must be one of dev/test/staging/prod")
        return v

    @field_validator("LOG_LEVEL")
    @classmethod
    def _check_log_level(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError("LOG_LEVEL must be one of DEBUG/INFO/WARNING/ERROR/CRITICAL")
        return v

    @field_validator("OBJECT_STORAGE_LOCAL_MODE")
    @classmethod
    def _check_local_mode(cls, v: str) -> str:
        v = v.strip().lower()
        if v not in {"filesystem", "minio"}:
            raise ValueError("OBJECT_STORAGE_LOCAL_MODE must be filesystem or minio")
        return v

    @field_validator("VECTOR_DISTANCE_METRIC")
    @classmethod
    def _check_metric(cls, v: str) -> str:
        v = v.strip().lower()
        if v not in {"cosine", "dot", "euclid"}:
            raise ValueError("VECTOR_DISTANCE_METRIC must be one of cosine/dot/euclid")
        return v

    @field_validator("DB_POOL_SIZE", "UPLOAD_MAX_SIZE_MB", "RETRIEVAL_TOP_K", "EMBEDDING_DIM")
    @classmethod
    def _check_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("must be a positive integer")
        return v

    @model_validator(mode="after")
    def _check_upload_extensions(self) -> "Settings":
        """UPLOAD_ALLOWED_EXTENSIONS 必须是 extractor 注册表的子集（fail-fast）。"""
        from app.usecases.ingest_usecase import EXTRACTORS  # 延迟导入避免循环依赖

        unknown = [e for e in self.upload_allowed_extensions if e not in EXTRACTORS]
        if unknown:
            raise ValueError(
                f"UPLOAD_ALLOWED_EXTENSIONS contains unsupported extensions {unknown}; "
                f"supported: {sorted(EXTRACTORS)}"
            )
        return self

    # ---- 派生属性 ----
    @property
    def upload_allowed_extensions(self) -> list[str]:
        return [e.strip().lower().lstrip(".") for e in self.UPLOAD_ALLOWED_EXTENSIONS.split(",") if e.strip()]

    @property
    def upload_max_size_bytes(self) -> int:
        return self.UPLOAD_MAX_SIZE_MB * 1024 * 1024

    @property
    def vector_chunks_collection(self) -> str:
        return f"{self.VECTOR_DB_COLLECTION_PREFIX}_{VECTOR_CHUNKS_COLLECTION_SUFFIX}"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    def safe_dump(self) -> dict:
        """生效配置脱敏导出（SECRET → ***），用于启动日志。"""
        data = self.model_dump()
        for key in SECRET_FIELDS:
            if data.get(key):
                data[key] = "***"
        return data


@lru_cache
def get_settings() -> Settings:
    return Settings()
