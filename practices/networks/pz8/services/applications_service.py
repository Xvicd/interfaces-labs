# -*- coding: utf-8 -*-
"""PZ8: отдельный сервис заявок (порт 8019)."""
from __future__ import annotations

import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parents[1]))

from _shared.data import connect, init_applications  # noqa: E402
from _shared.errors import ValidationError  # noqa: E402
from _shared.runtime import Service, run  # noqa: E402
from _shared.specs import applications_spec  # noqa: E402

PORT = int(os.getenv("PZ8_APPLICATIONS_PORT", "8019"))
DB = BASE.parent / "data" / "applications.db"
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")
init_applications(DB)


def _text(value: object, field: str, min_len: int = 1) -> str:
    text = str(value or "").strip()
    if len(text) < min_len:
        raise ValidationError(f"Поле «{field}» обязательно", details={"field": field})
    return text


def handle(method: str, path: str, query: dict, body: dict) -> tuple[int, dict]:
    if method == "GET" and path == "/health":
        return 200, {"status": "ok", "service": "applications", "version": "PZ8"}
    if method == "GET" and path == "/api/v1/applications":
        with connect(DB) as conn:
            rows = conn.execute("SELECT * FROM applications ORDER BY created_at DESC").fetchall()
        return 200, {"items": [dict(row) for row in rows]}
    if method == "POST" and path == "/api/v1/applications":
        title = _text(body.get("title"), "title", 3)
        authors = _text(body.get("authors"), "authors", 3)
        doi = _text(body.get("doi"), "doi")
        reason = _text(body.get("reason"), "reason", 10)
        file_name = _text(body.get("file_name"), "file_name")
        if not DOI_RE.match(doi):
            raise ValidationError("DOI должен иметь формат 10.xxxx/...", details={"field": "doi"})
        if not file_name.lower().endswith(".pdf"):
            raise ValidationError("Прикрепите PDF-файл", details={"field": "file_name"})
        application = {
            "id": "APP-" + uuid4().hex[:8].upper(),
            "title": title,
            "authors": authors,
            "doi": doi,
            "reason": reason,
            "file_name": file_name,
            "status": "SUBMITTED",
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        with connect(DB) as conn:
            conn.execute(
                """INSERT INTO applications
                   (id, title, authors, doi, reason, file_name, status, created_at)
                   VALUES (:id, :title, :authors, :doi, :reason, :file_name, :status, :created_at)""",
                application,
            )
            conn.commit()
        return 201, {"application": application}
    raise ValidationError(f"Маршрут {method} {path} не найден")


service = Service(
    name="PZ8 Applications",
    port=PORT,
    handler=handle,
    spec=applications_spec("PZ8 Applications Service"),
    web_dir=BASE.parent / "web",
)

if __name__ == "__main__":
    run(service)
