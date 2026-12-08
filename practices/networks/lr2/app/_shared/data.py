# -*- coding: utf-8 -*-
"""SQLite-помощники для отдельных сервисов."""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

PUB_SCHEMA = """
CREATE TABLE IF NOT EXISTS publications (
    id TEXT PRIMARY KEY, title TEXT NOT NULL, abstract TEXT NOT NULL,
    authors TEXT NOT NULL, year INTEGER NOT NULL, doi TEXT NOT NULL,
    citations INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL
);
"""

APP_SCHEMA = """
CREATE TABLE IF NOT EXISTS applications (
    id TEXT PRIMARY KEY, title TEXT NOT NULL, authors TEXT NOT NULL,
    doi TEXT NOT NULL, reason TEXT NOT NULL, file_name TEXT NOT NULL,
    status TEXT NOT NULL, created_at TEXT NOT NULL
);
"""


@contextmanager
def connect(path: Path) -> Iterator[sqlite3.Connection]:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_publications(db_path: Path, seed_path: Path) -> None:
    with connect(db_path) as conn:
        conn.executescript(PUB_SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM publications").fetchone()[0]:
            return
        data = json.loads(seed_path.read_text(encoding="utf-8"))["publications"]
        conn.executemany(
            """INSERT INTO publications
               (id, title, abstract, authors, year, doi, citations, status)
               VALUES (:id, :title, :abstract, :authors, :year, :doi, :citations, :status)""",
            data,
        )
        conn.commit()


def init_applications(db_path: Path) -> None:
    with connect(db_path) as conn:
        conn.executescript(APP_SCHEMA)
        conn.commit()


def search_publications(db_path: Path, q: str, limit: int = 20) -> list[dict]:
    pattern = f"%{q}%"
    with connect(db_path) as conn:
        rows = conn.execute(
            """SELECT * FROM publications
               WHERE title LIKE ? OR abstract LIKE ? OR authors LIKE ?
               ORDER BY citations DESC LIMIT ?""",
            (pattern, pattern, pattern, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def get_publication(db_path: Path, publication_id: str) -> dict | None:
    with connect(db_path) as conn:
        row = conn.execute("SELECT * FROM publications WHERE id = ?", (publication_id,)).fetchone()
    return dict(row) if row else None
