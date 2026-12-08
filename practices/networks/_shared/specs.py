# -*- coding: utf-8 -*-
"""Общие схемы и спецификации для отдельных сервисов."""
from __future__ import annotations

from copy import deepcopy

PUBLICATION = {
    "type": "object",
    "properties": {
        "id": {"type": "string", "example": "PUB-001"},
        "title": {"type": "string"},
        "abstract": {"type": "string"},
        "authors": {"type": "string"},
        "year": {"type": "integer"},
        "doi": {"type": "string"},
        "citations": {"type": "integer"},
        "status": {"type": "string"},
    },
}

ERROR = {
    "type": "object",
    "properties": {
        "error": {
            "type": "object",
            "properties": {
                "code": {"type": "string"},
                "message": {"type": "string"},
                "details": {"type": "object"},
            },
        }
    },
}


def spec(title: str, description: str, paths: dict, schemas: dict) -> dict:
    return {
        "openapi": "3.0.3",
        "info": {"title": title, "version": "0.1.0", "description": description},
        "servers": [{"url": "/", "description": "Текущий сервис"}],
        "paths": paths,
        "components": {"schemas": {"Error": deepcopy(ERROR), **schemas}},
    }


def publication_spec(title: str = "ResiliLib Catalog Service") -> dict:
    return spec(
        title,
        "Отдельный сервис каталога. В PZ7 работает независимо от Q&A и заявок.",
        {
            "/health": {
                "get": {
                    "summary": "Проверка сервиса",
                    "responses": {"200": {"description": "OK"}},
                }
            },
            "/api/v1/publications": {
                "get": {
                    "summary": "Поиск публикаций",
                    "parameters": [
                        {"name": "q", "in": "query", "schema": {"type": "string"}, "example": "RAG"},
                        {"name": "limit", "in": "query", "schema": {"type": "integer", "default": 20}},
                    ],
                    "responses": {
                        "200": {
                            "description": "Список",
                            "content": {"application/json": {"schema": {
                                "type": "object",
                                "properties": {
                                    "items": {"type": "array", "items": {"$ref": "#/components/schemas/Publication"}},
                                    "count": {"type": "integer"},
                                },
                            }}},
                        }
                    },
                }
            },
            "/api/v1/publications/{id}": {
                "get": {
                    "summary": "Публикация по id",
                    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "string"}}],
                    "responses": {"200": {"description": "Публикация"}},
                }
            },
        },
        {"Publication": deepcopy(PUBLICATION)},
    )


def qa_spec(title: str = "ResiliLib Q&A Service") -> dict:
    return spec(
        title,
        "Отдельный сервис Q&A. Обращается к каталогу по HTTP, а не читает его БД.",
        {
            "/health": {"get": {"summary": "Проверка сервиса", "responses": {"200": {"description": "OK"}}}},
            "/api/v1/qa": {
                "post": {
                    "summary": "Задать вопрос",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {
                            "type": "object",
                            "required": ["question"],
                            "properties": {"question": {"type": "string", "example": "Что такое RAG-контур?"}},
                        }}},
                    },
                    "responses": {"200": {"description": "Ответ с цитатами"}},
                }
            },
        },
        {"Citation": {"type": "object"}, "QaResponse": {"type": "object"}},
    )


def applications_spec(title: str = "ResiliLib Applications Service") -> dict:
    return spec(
        title,
        "Отдельный сервис заявок в фонд со своей базой SQLite.",
        {
            "/health": {"get": {"summary": "Проверка сервиса", "responses": {"200": {"description": "OK"}}}},
            "/api/v1/applications": {
                "get": {"summary": "Список заявок", "responses": {"200": {"description": "Список"}}},
                "post": {
                    "summary": "Подать заявку",
                    "requestBody": {
                        "required": True,
                        "content": {"application/json": {"schema": {
                            "type": "object",
                            "required": ["title", "authors", "doi", "reason", "file_name"],
                            "properties": {
                                "title": {"type": "string"},
                                "authors": {"type": "string"},
                                "doi": {"type": "string", "example": "10.15829/test-2026-01"},
                                "reason": {"type": "string"},
                                "file_name": {"type": "string", "example": "article.pdf"},
                            },
                        }}},
                    },
                    "responses": {"201": {"description": "Создана"}},
                },
            },
        },
        {"Application": {"type": "object"}},
    )
