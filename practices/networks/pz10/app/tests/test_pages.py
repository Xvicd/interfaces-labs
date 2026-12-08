# -*- coding: utf-8 -*-
"""Тесты серверного рендеринга Jinja-страниц."""
from __future__ import annotations

import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from app.application.application_service import ApplicationService
from app.application.catalog_service import CatalogService
from app.application.qa_service import QAService
from app.config import settings
from app.infrastructure.db import Database
from app.infrastructure.repositories import ApplicationRepository, PublicationRepository
from app.pages import Pages

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed.json"


class PagesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        db = Database(Path(self.tmp.name) / "test.db")
        db.initialize(SEED)
        publications = PublicationRepository(db)
        self.pages = Pages(
            replace(settings, db_path=Path(self.tmp.name) / "test.db"),
            CatalogService(publications),
            QAService(publications),
            ApplicationService(ApplicationRepository(db)),
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_catalog_page_is_rendered(self) -> None:
        page = self.pages.get("/", {})
        self.assertEqual(page.status, 200)
        self.assertIn("Каталог публикаций", page.html)
        self.assertIn("PUB-001", page.html)

    def test_publication_page_is_rendered(self) -> None:
        page = self.pages.get("/publications/PUB-001", {})
        self.assertEqual(page.status, 200)
        self.assertIn("Аннотация", page.html)

    def test_qa_form_post_returns_answer(self) -> None:
        page = self.pages.post("/qa", {"question": "Что такое RAG-контур?"})
        self.assertEqual(page.status, 200)
        self.assertIn("Синтезированный ответ", page.html)
        self.assertIn("Источники", page.html)

    def test_application_form_post_creates_application(self) -> None:
        page = self.pages.post("/applications", {
            "title": "Jinja-статья",
            "authors": "Иванов И.И.",
            "doi": "10.15829/test-2026-01",
            "reason": "Проверка Jinja-формы",
            "file_name": "article.pdf",
        })
        self.assertEqual(page.status, 201)
        self.assertIn("APP-", page.html)

    def test_not_found_page(self) -> None:
        page = self.pages.not_found()
        self.assertEqual(page.status, 404)


if __name__ == "__main__":
    unittest.main()
