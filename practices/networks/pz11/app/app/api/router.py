# -*- coding: utf-8 -*-
"""HTTP-маршруты приложения и преобразование доменных объектов в JSON."""

from __future__ import annotations

from dataclasses import asdict
from urllib.parse import parse_qs

from app.application.application_service import ApplicationService
from app.application.auth_ingestion import AuthService, IngestionService
from app.application.catalog_service import CatalogService
from app.application.qa_service import QAService
from app.api.openapi import OPENAPI_SPEC
from app.shared.errors import AppError, NotFoundError, ValidationError


class Router:
    def __init__(
        self,
        catalog: CatalogService,
        qa: QAService,
        applications: ApplicationService,
        auth: AuthService,
        ingestion: IngestionService,
    ) -> None:
        self.catalog = catalog
        self.qa = qa
        self.applications = applications
        self.auth = auth
        self.ingestion = ingestion

    def dispatch(self, method: str, path: str, query: str, body: dict) -> tuple[int, dict]:
        try:
            return self._dispatch(method, path, query, body)
        except AppError as exc:
            return exc.status_code, {
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                }
            }

    def _dispatch(self, method: str, path: str, query: str, body: dict) -> tuple[int, dict]:
        params = parse_qs(query or "")
        if method == "GET" and path == "/health":
            return 200, {"status": "ok", "service": "resilib-app"}

        if method == "GET" and path == "/openapi.json":
            return 200, OPENAPI_SPEC

        if method == "GET" and path == "/api/v1/publications":
            text = (params.get("q") or [""])[0]
            year_from = params.get("year_from")
            limit = int((params.get("limit") or ["20"])[0])
            items = self.catalog.search(
                text,
                int(year_from[0]) if year_from and year_from[0] else None,
                limit,
            )
            return 200, {"items": [asdict(item) for item in items], "count": len(items)}

        if method == "GET" and path.startswith("/api/v1/publications/"):
            publication_id = path.rsplit("/", 1)[-1]
            return 200, asdict(self.catalog.get(publication_id))

        if method == "POST" and path == "/api/v1/qa":
            return 200, self.qa.ask(str(body.get("question", "")))

        if method == "GET" and path == "/api/v1/applications":
            return 200, {"items": [asdict(item) for item in self.applications.list()]}

        if method == "POST" and path == "/api/v1/applications":
            application = self.applications.submit(body)
            return 201, {"application": asdict(application)}

        if method == "POST" and path == "/api/v1/auth/login":
            return 200, self.auth.login(str(body.get("email", "")), str(body.get("password", "")))

        if method == "POST" and path == "/api/v1/ingestion/upload":
            try:
                size = int(body.get("size_bytes", 0))
            except (TypeError, ValueError) as exc:
                raise ValidationError("size_bytes должен быть числом") from exc
            return 202, {"job": self.ingestion.register(str(body.get("file_name", "")), size)}

        raise NotFoundError(f"Маршрут {method} {path} не найден")
