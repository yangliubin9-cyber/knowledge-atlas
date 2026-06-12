"""统一错误响应结构（HARD）：{"error": {code, message, request_id, details}}。"""
from __future__ import annotations


def assert_error_envelope(body: dict):
    assert "error" in body
    err = body["error"]
    assert set(err.keys()) == {"code", "message", "request_id", "details"}
    assert err["code"].isupper()


def test_404_unknown_route(client):
    resp = client.get("/api/v1/no-such-resource")
    assert resp.status_code == 404
    body = resp.json()
    assert_error_envelope(body)
    assert body["error"]["code"] == "NOT_FOUND"


def test_validation_error_envelope(client):
    resp = client.post("/api/v1/llm-providers", json={})
    assert resp.status_code == 422
    body = resp.json()
    assert_error_envelope(body)
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert body["error"]["details"]["errors"]


def test_request_id_passthrough(client):
    resp = client.get("/api/v1/no-such-resource", headers={"X-Request-Id": "trace-abc-123"})
    assert resp.headers.get("x-request-id") == "trace-abc-123"
    assert resp.json()["error"]["request_id"] == "trace-abc-123"
