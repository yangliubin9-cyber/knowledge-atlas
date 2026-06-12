"""三探针 + /metrics（test 环境无外部依赖：live/startup 200，ready 503）。"""
from __future__ import annotations


def test_live_returns_200(client):
    resp = client.get("/healthz/live")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    assert resp.headers.get("x-request-id")


def test_startup_returns_200_after_lifespan(client):
    resp = client.get("/healthz/startup")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_ready_reports_dependencies(client):
    resp = client.get("/healthz/ready")
    # 测试环境无 postgres/redis/qdrant：允许 503，但结构必须完整
    assert resp.status_code in (200, 503)
    body = resp.json()
    assert set(body["checks"].keys()) == {"database", "cache", "vector_db"}
    if resp.status_code == 503:
        assert body["status"] == "degraded"


def test_metrics_endpoint(client):
    resp = client.get("/metrics")
    assert resp.status_code == 200
    assert "http_requests_total" in resp.text
