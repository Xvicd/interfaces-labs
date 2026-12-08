# -*- coding: utf-8 -*-
"""Серверный рендеринг страниц на Jinja2 для PZ10."""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qs

from app.application.application_service import ApplicationService
from app.application.catalog_service import CatalogService
from app.application.qa_service import QAService
from app.config import Settings
from app.shared.errors import NotFoundError, ValidationError


@dataclass(frozen=True, slots=True)
class PageResponse:
    status: int
    html: str


class Pages:
    def __init__(
        self,
        settings: Settings,
        catalog: CatalogService,
        qa: QAService,
        applications: ApplicationService,
    ) -> None:
        sys.path.insert(0, str(settings.vendor_dir))
        from jinja2 import Environment, FileSystemLoader, select_autoescape

        self._catalog = catalog
        self._qa = qa
        self._applications = applications
        self._env = Environment(
            loader=FileSystemLoader(str(settings.template_dir)),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def _render(self, template: str, status: int = 200, **context) -> PageResponse:
        return PageResponse(status, self._env.get_template(template).render(**context))

    @staticmethod
    def _param(query: dict, name: str, default: str = "") -> str:
        values = query.get(name) or [default]
        return str(values[0])

    def get(self, path: str, query: dict) -> PageResponse | None:
        if path in ("/", "/index.html"):
            q = self._param(query, "q").strip()
            publications = []
            error = ""
            try:
                publications = self._catalog.search(q)
            except ValidationError as exc:
                error = exc.message
            return self._render(
                "catalog.html",
                publications=publications,
                q=q,
                error=error,
                active="catalog",
                count=len(publications),
            )

        if path.startswith("/publications/"):
            publication_id = path.rsplit("/", 1)[-1]
            try:
                publication = self._catalog.get(publication_id)
            except NotFoundError:
                return self._render("404.html", status=404, active="catalog")
            return self._render("publication.html", publication=publication, active="catalog")

        if path == "/qa":
            question = self._param(query, "q")
            if question and self._param(query, "answer") == "1":
                return self.post("/qa", {"question": question})
            return self._render(
                "qa.html",
                question=question,
                answer=None,
                citations=[],
                error="",
                active="qa",
            )

        if path == "/applications/new":
            return self._render("application.html", form={}, errors=[], active="application")

        return None

    def not_found(self) -> PageResponse:
        return self._render("404.html", status=404, active="catalog")

    def post(self, path: str, form: dict) -> PageResponse | None:
        if path == "/qa":
            question = str(form.get("question", "")).strip()
            try:
                result = self._qa.ask(question)
            except ValidationError as exc:
                return self._render(
                    "qa.html",
                    question=question,
                    answer=None,
                    citations=[],
                    error=exc.message,
                    active="qa",
                )
            return self._render(
                "qa.html",
                question=question,
                answer=result["answer"],
                citations=result["citations"],
                confidence=result["confidence"],
                error="",
                active="qa",
            )

        if path == "/applications":
            payload = {
                "title": form.get("title", ""),
                "authors": form.get("authors", ""),
                "doi": form.get("doi", ""),
                "reason": form.get("reason", ""),
                "file_name": form.get("file_name", ""),
            }
            try:
                application = self._applications.submit(payload)
            except ValidationError as exc:
                return self._render(
                    "application.html",
                    form=payload,
                    errors=[exc.message],
                    active="application",
                    status=422,
                )
            return self._render("application_success.html", application=application, active="application", status=201)

        return None
