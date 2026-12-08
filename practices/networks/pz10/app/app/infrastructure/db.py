# -*- coding: utf-8 -*-
"""SQLite-хранилище демонстрационного приложения."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

SCHEMA = """
CREATE TABLE IF NOT EXISTS publications (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    abstract TEXT NOT NULL,
    authors TEXT NOT NULL,
    year INTEGER NOT NULL,
    doi TEXT NOT NULL UNIQUE,
    citations INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'PUBLISHED'
);
CREATE TABLE IF NOT EXISTS applications (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    authors TEXT NOT NULL,
    doi TEXT NOT NULL,
    reason TEXT NOT NULL,
    file_name TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ingestion_jobs (
    id TEXT PRIMARY KEY,
    file_name TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


class Database:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def initialize(self, seed_path: Path) -> None:
        with self.connect() as conn:
            conn.executescript(SCHEMA)
            count = conn.execute("SELECT COUNT(*) FROM publications").fetchone()[0]
            if count:
                return
            seed = json.loads(seed_path.read_text(encoding="utf-8"))
            conn.executemany(
                """INSERT INTO publications
                   (id, title, abstract, authors, year, doi, citations, status)
                   VALUES (:id, :title, :abstract, :authors, :year, :doi, :citations, :status)""",
                seed["publications"],
            )
            conn.executemany(
                "INSERT INTO users (id, email, password_hash, role) VALUES (:id, :email, :password_hash, :role)",
                seed["users"],
            )
            conn.commit()
