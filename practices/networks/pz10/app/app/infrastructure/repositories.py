# -*- coding: utf-8 -*-
"""Репозитории: единственное место, где приложение знает про SQL."""

from __future__ import annotations

import sqlite3

from app.domain.models import Application, Publication
from app.infrastructure.db import Database


class PublicationRepository:
    def __init__(self, db: Database) -> None:
        self._db = db

    def search(self, text: str, year_from: int | None = None, limit: int = 20) -> list[Publication]:
        pattern = f"%{text}%"
        sql = """SELECT * FROM publications
                 WHERE (title LIKE ? OR abstract LIKE ? OR authors LIKE ?)"""
        params: list[object] = [pattern, pattern, pattern]
        if year_from is not None:
            sql += " AND year >= ?"
            params.append(year_from)
        sql += " ORDER BY citations DESC, year DESC LIMIT ?"
        params.append(limit)
        with self._db.connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._to_publication(row) for row in rows]

    def search_terms(self, terms: list[str], limit: int = 3) -> list[Publication]:
        if not terms:
            return []
        clauses = " OR ".join("title LIKE ? OR abstract LIKE ?" for _ in terms)
        params: list[object] = []
        for term in terms:
            params.extend([f"%{term}%", f"%{term}%"])
        params.append(limit)
        with self._db.connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM publications WHERE {clauses} ORDER BY citations DESC LIMIT ?",
                params,
            ).fetchall()
        return [self._to_publication(row) for row in rows]

    def get(self, publication_id: str) -> Publication | None:
        with self._db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM publications WHERE id = ?", (publication_id,)
            ).fetchone()
        return self._to_publication(row) if row else None

    @staticmethod
    def _to_publication(row: sqlite3.Row) -> Publication:
        return Publication(
            id=row["id"],
            title=row["title"],
            abstract=row["abstract"],
            authors=row["authors"],
            year=row["year"],
            doi=row["doi"],
            citations=row["citations"],
            status=row["status"],
        )


class ApplicationRepository:
    def __init__(self, db: Database) -> None:
        self._db = db

    def create(self, application: Application) -> Application:
        with self._db.connect() as conn:
            conn.execute(
                """INSERT INTO applications
                   (id, title, authors, doi, reason, file_name, status, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    application.id,
                    application.title,
                    application.authors,
                    application.doi,
                    application.reason,
                    application.file_name,
                    application.status,
                    application.created_at,
                ),
            )
            conn.commit()
        return application

    def list(self) -> list[Application]:
        with self._db.connect() as conn:
            rows = conn.execute("SELECT * FROM applications ORDER BY created_at DESC").fetchall()
        return [
            Application(
                id=row["id"],
                title=row["title"],
                authors=row["authors"],
                doi=row["doi"],
                reason=row["reason"],
                file_name=row["file_name"],
                status=row["status"],
                created_at=row["created_at"],
            )
            for row in rows
        ]


class UserRepository:
    def __init__(self, db: Database) -> None:
        self._db = db

    def get_by_email(self, email: str) -> dict | None:
        with self._db.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        return dict(row) if row else None


class IngestionRepository:
    def __init__(self, db: Database) -> None:
        self._db = db

    def create(self, job: dict) -> dict:
        with self._db.connect() as conn:
            conn.execute(
                """INSERT INTO ingestion_jobs
                   (id, file_name, size_bytes, status, created_at)
                   VALUES (:id, :file_name, :size_bytes, :status, :created_at)""",
                job,
            )
            conn.commit()
        return job
