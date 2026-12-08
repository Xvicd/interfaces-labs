# -*- coding: utf-8 -*-
"""Unit-тесты прикладных сценариев на временной SQLite."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app.application.application_service import ApplicationService
from app.application.auth_ingestion import AuthService, IngestionService
from app.application.catalog_service import CatalogService
from app.application.qa_service import QAService
from app.api.openapi import OPENAPI_SPEC
from app.infrastructure.db import Database
from app.infrastructure.repositories import (
    ApplicationRepository,
    IngestionRepository,
    PublicationRepository,
    UserRepository,
)
from app.shared.errors import AuthError, ValidationError

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed.json"


class AppServicesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.tmp.name) / "test.db")
        self.db.initialize(SEED)
        self.publications = PublicationRepository(self.db)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_catalog_search_and_get(self) -> None:
        service = CatalogService(self.publications)
        items = service.search("RAG")
        self.assertGreaterEqual(len(items), 1)
        self.assertIn("RAG", items[0].title + items[0].abstract)
        self.assertEqual(service.get(items[0].id).id, items[0].id)

    def test_catalog_rejects_short_query(self) -> None:
        with self.assertRaises(ValidationError):
            CatalogService(self.publications).search("R")

    def test_qa_returns_answer_and_citations(self) -> None:
        result = QAService(self.publications).ask(
            "Какие механизмы обеспечивают отказоустойчивость RAG при отказе GPU?"
        )
        self.assertTrue(result["answer"])
        self.assertGreaterEqual(len(result["citations"]), 1)
        self.assertGreater(result["confidence"], 0)

    def test_application_validation_and_creation(self) -> None:
        service = ApplicationService(ApplicationRepository(self.db))
        payload = {
            "title": "Новая публикация о RAG",
            "authors": "Иванов И.И.",
            "doi": "10.15829/test-2026-01",
            "reason": "Публикация соответствует тематике фонда",
            "file_name": "article.pdf",
        }
        created = service.submit(payload)
        self.assertTrue(created.id.startswith("APP-"))
        self.assertEqual(len(service.list()), 1)
        with self.assertRaises(ValidationError):
            service.submit({**payload, "doi": "not-a-doi"})

    def test_auth_demo_user(self) -> None:
        service = AuthService(UserRepository(self.db))
        token = service.login("researcher@resilib.local", "resilib")
        self.assertTrue(token["token"])
        with self.assertRaises(AuthError):
            service.login("researcher@resilib.local", "wrong")

    def test_ingestion_job(self) -> None:
        service = IngestionService(IngestionRepository(self.db))
        job = service.register("paper.pdf", 1024)
        self.assertEqual(job["status"], "PENDING")
        with self.assertRaises(ValidationError):
            service.register("paper.docx", 1024)

    def test_openapi_spec_covers_main_endpoints(self) -> None:
        self.assertEqual(OPENAPI_SPEC["openapi"], "3.0.3")
        for path in (
            "/health",
            "/api/v1/publications",
            "/api/v1/qa",
            "/api/v1/applications",
            "/api/v1/auth/login",
            "/api/v1/ingestion/upload",
        ):
            self.assertIn(path, OPENAPI_SPEC["paths"])
        self.assertIn("Publication", OPENAPI_SPEC["components"]["schemas"])


if __name__ == "__main__":
    unittest.main()
