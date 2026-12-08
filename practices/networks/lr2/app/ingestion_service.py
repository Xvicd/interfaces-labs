# -*- coding: utf-8 -*-
"""LR2: ingestion-сервис (порт 8035)."""
from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from _shared.data import connect  # noqa: E402
from _shared.errors import ValidationError  # noqa: E402
from _shared.runtime import Service, run  # noqa: E402
from _shared.specs import spec  # noqa: E402

PORT = int(os.getenv("LR2_INGESTION_PORT", "8035"))
DB = BASE / "data" / "ingestion.db"


def init_db() -> None:
    with connect(DB) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS ingestion_jobs (
            id TEXT PRIMARY KEY, file_name TEXT NOT NULL,
            size_bytes INTEGER NOT NULL, status TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """)
        conn.commit()


init_db()


def handle(method: str, path: str, query: dict, body: dict) -> tuple[int, dict]:
    if method == "GET" and path == "/health":
        return 200, {"status": "ok", "service": "ingestion", "version": "LR2"}
    if method == "GET" and path == "/api/v1/ingestion/jobs":
        with connect(DB) as conn:
            rows = conn.execute("SELECT * FROM ingestion_jobs ORDER BY created_at DESC").fetchall()
        return 200, {"items": [dict(row) for row in rows]}
    if method == "POST" and path == "/api/v1/ingestion/upload":
        file_name = str(body.get("file_name", "")).strip()
        try:
            size = int(body.get("size_bytes", 0))
        except (TypeError, ValueError) as exc:
            raise ValidationError("size_bytes должен быть числом") from exc
        if not file_name.lower().endswith(".pdf"):
            raise ValidationError("Поддерживаются только PDF-файлы", details={"field": "file_name"})
        if size <= 0 or size > 50 * 1024 * 1024:
            raise ValidationError("Размер PDF должен быть до 50 МБ")
        job = {
            "id": "JOB-" + uuid4().hex[:8].upper(),
            "file_name": file_name,
            "size_bytes": size,
            "status": "PENDING",
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        with connect(DB) as conn:
            conn.execute(
                """INSERT INTO ingestion_jobs
                   (id, file_name, size_bytes, status, created_at)
                   VALUES (:id, :file_name, :size_bytes, :status, :created_at)""",
                job,
            )
            conn.commit()
        return 202, {"job": job}
    raise ValidationError(f"Маршрут {method} {path} не найден")


service = Service(
    name="LR2 Ingestion",
    port=PORT,
    handler=handle,
    spec=spec(
        "LR2 Ingestion Service",
        "Регистрация PDF-заданий. Отдельная БД resilib_ingestion_db.",
        {
            "/health": {"get": {"summary": "Проверка сервиса", "responses": {"200": {"description": "OK"}}}},
            "/api/v1/ingestion/upload": {
                "post": {
                    "summary": "Зарегистрировать PDF",
                    "requestBody": {"required": True, "content": {"application/json": {"schema": {
                        "type": "object", "required": ["file_name", "size_bytes"],
                        "properties": {
                            "file_name": {"type": "string", "example": "article.pdf"},
                            "size_bytes": {"type": "integer", "example": 1048576},
                        },
                    }}}},
                    "responses": {"202": {"description": "Задание создано"}, "422": {"description": "Ошибка"}},
                }
            },
        },
        {},
    ),
    web_dir=BASE / "web",
)

if __name__ == "__main__":
    run(service)
