# -*- coding: utf-8 -*-
"""Сценарии работы с каталогом."""

from __future__ import annotations

from app.domain.models import Publication
from app.infrastructure.repositories import PublicationRepository
from app.shared.errors import NotFoundError, ValidationError


class CatalogService:
    def __init__(self, publications: PublicationRepository) -> None:
        self._publications = publications

    def search(self, query: str, year_from: int | None = None, limit: int = 20) -> list[Publication]:
        text = (query or "").strip()
        if text and len(text) < 2:
            raise ValidationError("Введите минимум 2 символа для поиска", details={"field": "q"})
        if limit < 1 or limit > 50:
            raise ValidationError("limit должен быть от 1 до 50")
        return self._publications.search(text, year_from, limit)

    def get(self, publication_id: str) -> Publication:
        publication = self._publications.get(publication_id)
        if publication is None:
            raise NotFoundError("Публикация не найдена")
        return publication
