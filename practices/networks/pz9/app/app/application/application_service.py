# -*- coding: utf-8 -*-
"""Сценарий подачи заявки в фонд."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.domain.models import Application
from app.infrastructure.repositories import ApplicationRepository
from app.shared.errors import ValidationError
from app.shared.validation import require_doi, require_text


class ApplicationService:
    def __init__(self, applications: ApplicationRepository) -> None:
        self._applications = applications

    def submit(self, payload: dict) -> Application:
        title = require_text(payload.get("title"), "title", min_len=3)
        authors = require_text(payload.get("authors"), "authors", min_len=3)
        doi = require_doi(payload.get("doi"))
        reason = require_text(payload.get("reason"), "reason", min_len=10)
        file_name = require_text(payload.get("file_name"), "file_name", min_len=3)
        if not file_name.lower().endswith(".pdf"):
            raise ValidationError("Прикрепите PDF-файл", details={"field": "file_name"})

        application = Application(
            id="APP-" + uuid4().hex[:8].upper(),
            title=title,
            authors=authors,
            doi=doi,
            reason=reason,
            file_name=file_name,
            status="SUBMITTED",
            created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )
        return self._applications.create(application)

    def list(self) -> list[Application]:
        return self._applications.list()
