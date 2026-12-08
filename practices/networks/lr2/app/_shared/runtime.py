# -*- coding: utf-8 -*-
"""Мини-рантайм для отдельных учебных сервисов PZ7/PZ8.

Каждый сервис — самостоятельный HTTP-процесс со своим Swagger UI,
OpenAPI-спецификацией и SQLite. Никаких внешних зависимостей.
"""
from __future__ import annotations

import json
import mimetypes
import threading
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .errors import AppError


@dataclass
class Service:
    name: str
    port: int
    handler: callable
    spec: dict
    web_dir: Path
    host: str = "127.0.0.1"


DOCS_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} — Swagger UI</title>
  <link rel="stylesheet" href="/static/swagger/swagger-ui.css">
  <style>
    body {{ margin: 0; background: #fafafa; }}
    .swagger-ui .topbar {{ background: #0f172a; }}
    .swagger-ui .info .title {{ color: #0f172a; }}
  </style>
</head>
<body>
<div id="swagger-ui"></div>
<script src="/static/swagger/swagger-ui-bundle.js"></script>
<script>
  window.ui = SwaggerUIBundle({{
    url: "/openapi.json",
    dom_id: "#swagger-ui",
    deepLinking: true,
    presets: [SwaggerUIBundle.presets.apis],
    layout: "BaseLayout",
    tryItOutEnabled: true,
    docExpansion: "list",
    defaultModelsExpandDepth: 0,
    displayRequestDuration: true,
    filter: true,
  }});
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    server_version = "ResiliLibPractice/1.0"

    @property
    def service(self) -> Service:
        return self.server.service  # type: ignore[attr-defined]

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._serve_file(self.service.web_dir / "index.html", fallback={
                "service": self.service.name,
                "docs": "/docs",
                "openapi": "/openapi.json",
            })
            return
        if parsed.path in ("/docs", "/docs/"):
            html = DOCS_TEMPLATE.format(title=self.service.name)
            self._send_bytes(html.encode("utf-8"), "text/html; charset=utf-8")
            return
        if parsed.path == "/openapi.json":
            self._send_json(200, self.service.spec)
            return
        if parsed.path.startswith("/static/"):
            name = parsed.path.removeprefix("/static/")
            self._serve_file(self.service.web_dir / name)
            return
        self._dispatch("GET", parsed)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(body, dict):
                raise ValueError
        except (ValueError, json.JSONDecodeError):
            self._send_json(400, {"error": {"code": "bad_request", "message": "Некорректный JSON"}})
            return
        self._dispatch("POST", parsed, body)

    def _dispatch(self, method: str, parsed, body: dict | None = None) -> None:
        try:
            status, payload = self.service.handler(method, parsed.path, parse_qs(parsed.query), body or {})
            self._send_json(status, payload)
        except AppError as exc:
            self._send_json(exc.status_code, {
                "error": {"code": exc.code, "message": exc.message, "details": exc.details}
            })
        except Exception as exc:  # noqa: BLE001 - учебный сервис
            self._send_json(500, {
                "error": {"code": "internal_error", "message": str(exc)}
            })

    def _serve_file(self, path: Path, fallback: dict | None = None) -> None:
        if not path.is_file():
            if fallback is not None:
                self._send_json(200, fallback)
            else:
                self._send_json(404, {"error": {"code": "not_found", "message": "Файл не найден"}})
            return
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self._send_bytes(path.read_bytes(), content_type + "; charset=utf-8")

    def _send_json(self, status: int, payload: dict) -> None:
        self._send_bytes(json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                         "application/json; charset=utf-8", status)

    def _send_bytes(self, data: bytes, content_type: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt: str, *args: object) -> None:
        print(f"[{self.service.name}] {self.address_string()} {fmt % args}")


def run(service: Service) -> None:
    server = ThreadingHTTPServer((service.host, service.port), Handler)
    server.service = service  # type: ignore[attr-defined]
    print(f"{service.name}: http://{service.host}:{service.port}  /docs")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def run_services(services: list[Service]) -> None:
    threads = []
    for service in services:
        thread = threading.Thread(target=run, args=(service,), daemon=True)
        thread.start()
        threads.append(thread)
    for thread in threads:
        thread.join()
