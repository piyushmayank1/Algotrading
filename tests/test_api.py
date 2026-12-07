"""Tests for the FastAPI backend (app.api)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.api.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_config_endpoint_exposes_non_sensitive_settings() -> None:
    response = client.get("/config")
    assert response.status_code == 200
    body = response.json()
    assert body["environment"] == "research"
    assert body["capital"]["total_capital"] > 0


def test_config_endpoint_never_leaks_database_password() -> None:
    response = client.get("/config")
    assert "password" not in response.json()["database"]


def test_openapi_schema_is_generated() -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/health" in paths
    assert "/config" in paths
