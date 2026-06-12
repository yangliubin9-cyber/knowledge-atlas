# knowledge-atlas backend - 多阶段构建，非 root 运行
# 安装含 providers extra（懒加载 provider 适配器依赖，私有化交付按需激活）

FROM python:3.12-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# 依赖层：只 COPY pyproject.toml，用占位空包安装依赖，源码改动不破坏本层缓存
COPY pyproject.toml ./
RUN mkdir app && touch app/__init__.py \
    && pip install --no-cache-dir ".[providers]" \
    && rm -rf app

# 源码层：再 COPY app，仅重装项目自身（依赖已就位，--no-deps）
COPY app ./app
RUN pip install --no-cache-dir --no-deps .


FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    TZ=UTC

RUN useradd --create-home --uid 10001 appuser

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY app ./app
COPY alembic ./alembic
COPY alembic.ini ./

# /data/storage 是 compose 具名卷挂载点（OBJECT_STORAGE_LOCAL_PATH）；
# 必须在镜像内预建并 chown，具名卷首次初始化才会继承 appuser 属主（容器非 root 运行）
RUN mkdir -p /app/data/storage /data/storage && chown -R appuser:appuser /app /data/storage
USER appuser

EXPOSE 17001

# 探活：python urllib 探 /healthz/live（不依赖 curl/wget）
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import os,urllib.request;urllib.request.urlopen('http://127.0.0.1:%s/healthz/live' % os.environ.get('BACKEND_PORT','17001'), timeout=4)"

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${BACKEND_PORT:-17001}"]
