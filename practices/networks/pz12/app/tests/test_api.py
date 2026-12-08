# -*- coding: utf-8 -*-
"""Тесты Event Planner API на in-memory репозитории."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.repository import MemoryRepository


def build_client() -> TestClient:
    app = create_app(repository=MemoryRepository(), settings=Settings(use_memory=True))
    return TestClient(app)


def signup(client: TestClient, email: str = "student@example.com") -> None:
    response = client.post("/user/signup", json={"email": email, "password": "strong!!!"})
    assert response.status_code == 201, response.text


def event_payload(email: str = "student@example.com") -> dict:
    return {
        "title": "Docker workshop",
        "date": "2026-12-15T10:00:00Z",
        "location": "UUST, room 1-101",
        "description": "Практика по Docker Compose",
        "owner_email": email,
    }


def test_root_and_health() -> None:
    with build_client() as client:
        assert client.get("/").json()["service"] == "event-planner-api"
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["repository"] == "memory"


def test_signup_and_duplicate() -> None:
    with build_client() as client:
        signup(client)
        duplicate = client.post("/user/signup", json={"email": "student@example.com", "password": "strong!!!"})
        assert duplicate.status_code == 409


def test_login_ok_and_wrong_password() -> None:
    with build_client() as client:
        signup(client)
        ok = client.post("/user/login", json={"email": "student@example.com", "password": "strong!!!"})
        assert ok.status_code == 200
        bad = client.post("/user/login", json={"email": "student@example.com", "password": "wrong!!!"})
        assert bad.status_code == 401


def test_invalid_email_and_short_password() -> None:
    with build_client() as client:
        bad_email = client.post("/user/signup", json={"email": "not-an-email", "password": "strong!!!"})
        assert bad_email.status_code == 422
        short = client.post("/user/signup", json={"email": "a@b.ru", "password": "123"})
        assert short.status_code == 422


def test_create_list_get_event() -> None:
    with build_client() as client:
        signup(client)
        created = client.post("/event/", json=event_payload())
        assert created.status_code == 201, created.text
        event = created.json()
        assert event["title"] == "Docker workshop"
        assert client.get("/event/").json()[0]["id"] == event["id"]
        assert client.get(f"/event/{event['id']}").status_code == 200


def test_event_requires_registered_owner() -> None:
    with build_client() as client:
        response = client.post("/event/", json=event_payload("nobody@example.com"))
        assert response.status_code == 404


def test_missing_event_and_delete() -> None:
    with build_client() as client:
        signup(client)
        created = client.post("/event/", json=event_payload()).json()
        assert client.delete(f"/event/{created['id']}").status_code == 204
        assert client.get(f"/event/{created['id']}").status_code == 404
        assert client.delete("/event/does-not-exist").status_code == 404


def test_openapi_schema_available() -> None:
    with build_client() as client:
        schema = client.get("/openapi.json")
        assert schema.status_code == 200
        assert "/event/" in schema.json()["paths"]
