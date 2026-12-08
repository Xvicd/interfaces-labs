# -*- coding: utf-8 -*-
"""PZ8: API Gateway над тремя отдельными сервисами (порт 8020).

Код сервисов не объединён: gateway только маршрутизирует HTTP-запросы.
"""
from __future__ import annotations

import json
import mimetypes
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent
PORT = int(os.getenv("PZ8_GATEWAY_PORT", "8020"))
UPSTREAMS = {
    "/api/v1/publications": ("catalog", "http://127.0.0.1:8017"),
    "/api/v1/qa": ("qa", "http://127.0.0.1:8018"),
    "/api/v1/applications": ("applications", "http://127.0.0.1:8019"),
}

GATEWAY_SPEC = {
    "openapi": "3.0.3",
    "info": {
        "title": "PZ8 API Gateway",
        "version": "0.1.0",
        "description": "Единая точка входа; запросы проксируются в отдельные сервисы.",
    },
    "servers": [{"url": "/", "description": "Gateway"}],
    "paths": {
        "/api/v1/publications": {
            "get": {
                "summary": "Прокси в Catalog Service",
                "parameters": [{"name": "q", "in": "query", "schema": {"type": "string"}}],
                "responses": {"200": {"description": "Ответ каталога"}},
            }
        },
        "/api/v1/qa": {
            "post": {"summary": "Прокси в Q&A Service", "responses": {"200": {"description": "Ответ Q&A"}}}
        },
        "/api/v1/applications": {
            "get": {"summary": "Прокси в Applications Service", "responses": {"200": {"description": "Список"}}},
            "post": {"summary": "Прокси в Applications Service", "responses": {"201": {"description": "Создана"}}},
        },
    },
}


class Handler(BaseHTTPRequestHandler):
    server_version = "ResiliLibGateway/1.0"

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._serve_file(BASE / "web" / "index.html")
            return
        if parsed.path in ("/docs", "/docs/"):
            self._serve_file(BASE / "web" / "docs.html")
            return
        if parsed.path == "/openapi.json":
            self._send_json(200, GATEWAY_SPEC)
            return
        if parsed.path == "/health":
            self._send_json(200, {"status": "ok", "service": "gateway", "upstreams": list(UPSTREAMS)})
            return
        if parsed.path.startswith("/static/"):
            self._serve_file(BASE / "web" / parsed.path.removeprefix("/static/"))
            return
        self._proxy("GET", parsed)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        self._proxy("POST", parsed, self.rfile.read(length))

    def _proxy(self, method: str, parsed, body: bytes = b"") -> None:
        target = None
        base_url = None
        for prefix, (_, url) in UPSTREAMS.items():
            if parsed.path == prefix or parsed.path.startswith(prefix + "/"):
                target, base_url = prefix, url
                break
        if target is None:
            self._send_json(404, {"error": {"code": "not_found", "message": "Маршрут gateway не найден"}})
            return
        url = base_url + parsed.path
        if parsed.query:
            url += "?" + parsed.query
        request = urllib.request.Request(url, data=body or None, method=method)
        request.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                data = response.read()
                status = response.status
                content_type = response.headers.get("Content-Type", "application/json")
        except urllib.error.HTTPError as exc:
            data = exc.read()
            status = exc.code
            content_type = exc.headers.get("Content-Type", "application/json")
        except OSError as exc:
            self._send_json(502, {
                "error": {"code": "bad_gateway", "message": f"Сервис недоступен: {exc}"}
            })
            return
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _serve_file(self, path: Path) -> None:
        if not path.is_file():
            self._send_json(404, {"error": {"code": "not_found", "message": "Файл не найден"}})
            return
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status: int, payload: dict) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt: str, *args: object) -> None:
        print(f"[gateway] {self.address_string()} {fmt % args}")


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"PZ8 Gateway: http://127.0.0.1:{PORT}  /docs")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
