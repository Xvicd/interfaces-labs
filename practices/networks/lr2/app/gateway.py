# -*- coding: utf-8 -*-
"""LR2: API Gateway над пятью микросервисами (порт 8030)."""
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
PORT = int(os.getenv("LR2_GATEWAY_PORT", "8030"))
UPSTREAMS = {
    "/api/v1/auth": ("IAM", "http://127.0.0.1:8031"),
    "/api/v1/publications": ("Catalog", "http://127.0.0.1:8032"),
    "/api/v1/qa": ("Q&A", "http://127.0.0.1:8033"),
    "/api/v1/applications": ("Applications", "http://127.0.0.1:8034"),
    "/api/v1/ingestion": ("Ingestion", "http://127.0.0.1:8035"),
}


class Handler(BaseHTTPRequestHandler):
    server_version = "ResiliLibLR2Gateway/1.0"

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._file(BASE / "web" / "index.html")
            return
        if parsed.path in ("/docs", "/docs/"):
            self._file(BASE / "web" / "docs.html")
            return
        if parsed.path == "/health":
            self._json(200, {"status": "ok", "service": "gateway", "upstreams": {k: v[0] for k, v in UPSTREAMS.items()}})
            return
        if parsed.path.startswith("/static/"):
            self._file(BASE / "web" / parsed.path.removeprefix("/static/"))
            return
        self._proxy("GET", parsed)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        self._proxy("POST", parsed, self.rfile.read(length))

    def _proxy(self, method: str, parsed, body: bytes = b"") -> None:
        upstream = None
        for prefix, (_, url) in UPSTREAMS.items():
            if parsed.path == prefix or parsed.path.startswith(prefix + "/"):
                upstream = url
                break
        if upstream is None:
            self._json(404, {"error": {"code": "not_found", "message": "Маршрут gateway не найден"}})
            return
        url = upstream + parsed.path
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
            self._json(502, {"error": {"code": "bad_gateway", "message": str(exc)}})
            return
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _file(self, path: Path) -> None:
        if not path.is_file():
            self._json(404, {"error": {"code": "not_found", "message": "Файл не найден"}})
            return
        data = path.read_bytes()
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status: int, payload: dict) -> None:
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
    print(f"LR2 Gateway: http://127.0.0.1:{PORT}  /docs")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
