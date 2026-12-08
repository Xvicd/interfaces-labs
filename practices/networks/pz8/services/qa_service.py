# -*- coding: utf-8 -*-
"""PZ8: отдельный Q&A-сервис (порт 8018).

Сервис не читает БД каталога напрямую: он вызывает Catalog Service по HTTP.
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parents[1]))

from _shared.errors import ValidationError  # noqa: E402
from _shared.runtime import Service, run  # noqa: E402
from _shared.specs import qa_spec  # noqa: E402

PORT = int(os.getenv("PZ8_QA_PORT", "8018"))
CATALOG_URL = os.getenv("PZ8_CATALOG_URL", "http://127.0.0.1:8017")
STOP = {"какие", "какой", "что", "чем", "для", "при", "или", "это", "как", "такое"}


def _catalog(q: str, limit: int = 3) -> list[dict]:
    url = f"{CATALOG_URL}/api/v1/publications?q={urllib.parse.quote(q)}&limit={limit}"
    with urllib.request.urlopen(url, timeout=3) as response:
        return json.load(response).get("items", [])


def handle(method: str, path: str, query: dict, body: dict) -> tuple[int, dict]:
    if method == "GET" and path == "/health":
        return 200, {"status": "ok", "service": "qa", "version": "PZ8"}
    if method == "POST" and path == "/api/v1/qa":
        question = str(body.get("question", "")).strip()
        if len(question) < 5:
            raise ValidationError("Сформулируйте вопрос подробнее", details={"field": "question"})
        words = [w.lower() for w in re.findall(r"[А-Яа-яA-Za-z0-9\-]{4,}", question) if w.lower() not in STOP]
        items: list[dict] = []
        for word in words[:3]:
            try:
                items = _catalog(word)
            except OSError:
                items = []
            if items:
                break
        if not items and words:
            try:
                items = _catalog(words[0][:5])
            except OSError:
                items = []
        if not items:
            return 200, {
                "question": question,
                "answer": "В каталоге не найдено подходящих публикаций.",
                "citations": [],
                "confidence": 0.0,
            }
        top = items[0]
        return 200, {
            "question": question,
            "answer": f"Наиболее релевантна публикация «{top['title']}» ({top['year']}). {top['abstract']}",
            "citations": [
                {
                    "publication_id": item["id"],
                    "title": item["title"],
                    "authors": item["authors"],
                    "year": item["year"],
                    "page": 14,
                    "snippet": item["abstract"][:160] + "…",
                }
                for item in items
            ],
            "confidence": 0.9 if len(items) > 1 else 0.8,
        }
    raise ValidationError(f"Маршрут {method} {path} не найден")


service = Service(
    name="PZ8 Q&A",
    port=PORT,
    handler=handle,
    spec=qa_spec("PZ8 Q&A Service"),
    web_dir=BASE.parent / "web",
)

if __name__ == "__main__":
    run(service)
