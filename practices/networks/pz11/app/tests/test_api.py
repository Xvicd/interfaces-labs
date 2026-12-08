# -*- coding: utf-8 -*-
"""Интеграционные тесты HTTP API PZ11.

Запускают настоящее приложение в отдельном процессе на свободном порту
и проверяют коды, заголовки и JSON-контракты.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


class ApiTest(unittest.TestCase):
    server: subprocess.Popen | None = None
    base = ""
    tmp: tempfile.TemporaryDirectory | None = None

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        port = free_port()
        cls.base = f"http://127.0.0.1:{port}"
        env = os.environ.copy()
        env["PZ11_PORT"] = str(port)
        env["RESILIB_DB"] = str(Path(cls.tmp.name) / "api.db")
        cls.server = subprocess.Popen(
            [sys.executable, "run.py"],
            cwd=str(ROOT),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        deadline = time.time() + 15
        while time.time() < deadline:
            try:
                urllib.request.urlopen(cls.base + "/health", timeout=1)
                return
            except OSError:
                time.sleep(0.2)
        raise RuntimeError("PZ11 server did not start")

    @classmethod
    def tearDownClass(cls) -> None:
        if cls.server is not None:
            cls.server.terminate()
            try:
                cls.server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.server.kill()
        if cls.tmp is not None:
            cls.tmp.cleanup()

    def request(self, method: str, path: str, body: dict | None = None):
        data = None
        headers = {}
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                raw = response.read()
                content_type = response.headers.get("Content-Type", "")
                payload = json.loads(raw) if "application/json" in content_type else raw.decode("utf-8")
                return response.status, content_type, payload
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            content_type = exc.headers.get("Content-Type", "")
            payload = json.loads(raw) if "application/json" in content_type else raw.decode("utf-8")
            return exc.code, content_type, payload

    def test_health(self) -> None:
        status, content_type, payload = self.request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertIn("application/json", content_type)
        self.assertEqual(payload["status"], "ok")

    def test_swagger_ui_available(self) -> None:
        status, _, html = self.request("GET", "/docs")
        self.assertEqual(status, 200)
        self.assertIn("swagger-ui", html)

    def test_openapi_contract(self) -> None:
        status, _, spec = self.request("GET", "/openapi.json")
        self.assertEqual(status, 200)
        self.assertEqual(spec["openapi"], "3.0.3")
        self.assertEqual(len(spec["paths"]), 7)

    def test_catalog_returns_all_publications(self) -> None:
        status, _, payload = self.request("GET", "/api/v1/publications")
        self.assertEqual(status, 200)
        self.assertEqual(payload["count"], 5)

    def test_catalog_search(self) -> None:
        status, _, payload = self.request("GET", "/api/v1/publications?q=RAG")
        self.assertEqual(status, 200)
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["items"][0]["id"], "PUB-001")

    def test_publication_detail(self) -> None:
        status, _, payload = self.request("GET", "/api/v1/publications/PUB-001")
        self.assertEqual(status, 200)
        self.assertEqual(payload["doi"], "10.15829/resilib-2026-01")

    def test_publication_not_found(self) -> None:
        status, _, payload = self.request("GET", "/api/v1/publications/UNKNOWN")
        self.assertEqual(status, 404)
        self.assertEqual(payload["error"]["code"], "not_found")

    def test_short_search_query_validation(self) -> None:
        status, _, payload = self.request("GET", "/api/v1/publications?q=R")
        self.assertEqual(status, 422)
        self.assertEqual(payload["error"]["code"], "validation_error")

    def test_qa_positive(self) -> None:
        status, _, payload = self.request(
            "POST", "/api/v1/qa", {"question": "Что такое RAG-контур?"}
        )
        self.assertEqual(status, 200)
        self.assertTrue(payload["answer"])
        self.assertGreaterEqual(len(payload["citations"]), 1)

    def test_qa_validation(self) -> None:
        status, _, payload = self.request("POST", "/api/v1/qa", {"question": "?"})
        self.assertEqual(status, 422)
        self.assertEqual(payload["error"]["code"], "validation_error")

    def test_application_create(self) -> None:
        status, _, payload = self.request(
            "POST",
            "/api/v1/applications",
            {
                "title": "Тестовая API-статья",
                "authors": "Иванов И.И.",
                "doi": "10.15829/api-2026-01",
                "reason": "Проверка интеграционного теста",
                "file_name": "api.pdf",
            },
        )
        self.assertEqual(status, 201)
        self.assertTrue(payload["application"]["id"].startswith("APP-"))

    def test_application_validation(self) -> None:
        status, _, payload = self.request(
            "POST",
            "/api/v1/applications",
            {
                "title": "Статья",
                "authors": "Иванов И.И.",
                "doi": "not-a-doi",
                "reason": "Проверка ошибки",
                "file_name": "api.pdf",
            },
        )
        self.assertEqual(status, 422)
        self.assertEqual(payload["error"]["code"], "validation_error")

    def test_application_list(self) -> None:
        status, _, payload = self.request("GET", "/api/v1/applications")
        self.assertEqual(status, 200)
        self.assertIn("items", payload)

    def test_login_positive(self) -> None:
        status, _, payload = self.request(
            "POST", "/api/v1/auth/login",
            {"email": "researcher@resilib.local", "password": "resilib"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(payload["role"], "RESEARCHER")

    def test_login_negative(self) -> None:
        status, _, payload = self.request(
            "POST", "/api/v1/auth/login",
            {"email": "researcher@resilib.local", "password": "wrong"},
        )
        self.assertEqual(status, 401)
        self.assertEqual(payload["error"]["code"], "unauthorized")

    def test_ingestion_positive(self) -> None:
        status, _, payload = self.request(
            "POST", "/api/v1/ingestion/upload",
            {"file_name": "paper.pdf", "size_bytes": 1024},
        )
        self.assertEqual(status, 202)
        self.assertEqual(payload["job"]["status"], "PENDING")

    def test_ingestion_validation(self) -> None:
        status, _, payload = self.request(
            "POST", "/api/v1/ingestion/upload",
            {"file_name": "paper.docx", "size_bytes": 1024},
        )
        self.assertEqual(status, 422)
        self.assertEqual(payload["error"]["code"], "validation_error")

    def test_html_page_still_rendered(self) -> None:
        status, content_type, html = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", content_type)
        self.assertIn("Каталог публикаций", html)


if __name__ == "__main__":
    unittest.main()
