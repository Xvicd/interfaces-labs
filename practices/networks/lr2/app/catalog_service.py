# -*- coding: utf-8 -*-
"""LR2: сервис каталога (порт 8032)."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from urllib.parse import parse_qs

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from _shared.data import get_publication, init_publications, search_publications  # noqa: E402
from _shared.errors import NotFoundError  # noqa: E402
from _shared.runtime import Service, run  # noqa: E402
from _shared.specs import publication_spec  # noqa: E402

PORT = int(os.getenv("LR2_CATALOG_PORT", "8032"))
DB = BASE / "data" / "catalog.db"
SEED = BASE / "_shared" / "seed.json"
init_publications(DB, SEED)


def handle(method: str, path: str, query: dict, body: dict) -> tuple[int, dict]:
    if method == "GET" and path == "/health":
        return 200, {"status": "ok", "service": "catalog", "version": "LR2"}
    if method == "GET" and path == "/api/v1/publications":
        q = (query.get("q") or [""])[0]
        limit = int((query.get("limit") or ["20"])[0])
        items = search_publications(DB, q, max(1, min(limit, 50)))
        return 200, {"items": items, "count": len(items)}
    if method == "GET" and path.startswith("/api/v1/publications/"):
        publication = get_publication(DB, path.rsplit("/", 1)[-1])
        if publication is None:
            raise NotFoundError("Публикация не найдена")
        return 200, publication
    raise NotFoundError(f"Маршрут {method} {path} не найден")


service = Service(
    name="LR2 Catalog",
    port=PORT,
    handler=handle,
    spec=publication_spec("LR2 Catalog Service"),
    web_dir=BASE / "web",
)

if __name__ == "__main__":
    run(service)
