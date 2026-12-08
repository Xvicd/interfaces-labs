# -*- coding: utf-8 -*-
"""PZ10: HTTP-сервер с серверным рендерингом Jinja2."""
from __future__ import annotations

import json
import logging
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app.api.router import Router
from app.application.application_service import ApplicationService
from app.application.auth_ingestion import AuthService, IngestionService
from app.application.catalog_service import CatalogService
from app.application.qa_service import QAService
from app.config import settings
from app.infrastructure.db import Database
from app.infrastructure.repositories import (
    ApplicationRepository,
    IngestionRepository,
    PublicationRepository,
    UserRepository,
)
from app.pages import Pages

logger = logging.getLogger("resilib")


class AppContext:
    def __init__(self) -> None:
        db = Database(settings.db_path)
        db.initialize(settings.seed_path)
        publications = PublicationRepository(db)
        catalog = CatalogService(publications)
        qa = QAService(publications)
        applications = ApplicationService(ApplicationRepository(db))
        self.router = Router(
            catalog=catalog,
            qa=qa,
            applications=applications,
            auth=AuthService(UserRepository(db)),
            ingestion=IngestionService(IngestionRepository(db)),
        )
        self.pages = Pages(settings, catalog, qa, applications)
        self.web_dir = settings.web_dir


class Handler(BaseHTTPRequestHandler):
    server_version = "ResiliLibPZ10/1.0"

    @property
    def ctx(self) -> AppContext:
        return self.server.app  # type: ignore[attr-defined]

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in ("/docs", "/docs/"):
            self._serve_file(self.ctx.web_dir / "docs.html")
            return
        if parsed.path.startswith("/static/"):
            name = parsed.path.removeprefix("/static/")
            self._serve_file(self.ctx.web_dir / name)
            return
        page = self.ctx.pages.get(parsed.path, parse_qs(parsed.query))
        if page is not None:
            self._send_html(page.status, page.html)
            return
        if parsed.path in ("/api", "/api/"):
            self._send_html(404, "<h1>404</h1><p>API находится по /api/v1/…</p>")
            return
        if not parsed.path.startswith("/api/") and parsed.path not in ("/health", "/openapi.json"):
            page = self.ctx.pages.not_found()
            self._send_html(page.status, page.html)
            return
        status, payload = self.ctx.router.dispatch("GET", parsed.path, parsed.query, {})
        self._send_json(status, payload)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        content_type = self.headers.get("Content-Type", "")

        if parsed.path in ("/qa", "/applications") and "application/x-www-form-urlencoded" in content_type:
            form = {key: values[0] for key, values in parse_qs(raw.decode("utf-8")).items()}
            page = self.ctx.pages.post(parsed.path, form)
            if page is not None:
                self._send_html(page.status, page.html)
                return

        try:
            body = json.loads(raw or b"{}")
            if not isinstance(body, dict):
                raise ValueError("JSON object expected")
        except (ValueError, json.JSONDecodeError):
            self._send_json(400, {"error": {"code": "bad_request", "message": "Некорректный JSON"}})
            return
        status, payload = self.ctx.router.dispatch("POST", parsed.path, parsed.query, body)
        self._send_json(status, payload)

    def _serve_file(self, path: Path) -> None:
        if not path.is_file():
            self._send_json(404, {"error": {"code": "not_found", "message": "Файл не найден"}})
            return
        data = path.read_bytes()
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_html(self, status: int, html: str) -> None:
        data = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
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
        logger.info("%s - %s", self.address_string(), fmt % args)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    server = ThreadingHTTPServer((settings.host, settings.port), Handler)
    server.app = AppContext()  # type: ignore[attr-defined]
    print(f"ResiliLib PZ10 (Jinja UI): http://{settings.host}:{settings.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
