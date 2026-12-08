# -*- coding: utf-8 -*-
"""OpenAPI 3.0-описание API ResiliLib для Swagger UI."""

from __future__ import annotations

OPENAPI_SPEC = {
    "openapi": "3.0.3",
    "info": {
        "title": "ResiliLib API",
        "version": "0.1.0",
        "description": (
            "HTTP-API учебного приложения электронной библиотеки ResiliLib. "
            "Документация доступна по адресу /docs, спецификация — /openapi.json."
        ),
    },
    "servers": [
        {"url": "/", "description": "Текущий запущенный экземпляр"},
    ],
    "tags": [
        {"name": "Health", "description": "Проверка работоспособности"},
        {"name": "Catalog", "description": "Каталог публикаций"},
        {"name": "Q&A", "description": "Вопросы к RAG-ассистенту"},
        {"name": "Applications", "description": "Заявки в фонд"},
        {"name": "Auth", "description": "Демонстрационный вход"},
        {"name": "Ingestion", "description": "Регистрация PDF-заданий"},
    ],
    "paths": {
        "/health": {
            "get": {
                "tags": ["Health"],
                "summary": "Проверка работоспособности",
                "operationId": "health",
                "responses": {
                    "200": {
                        "description": "Сервис работает",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/Health"},
                                "example": {"status": "ok", "service": "resilib-app"},
                            }
                        },
                    }
                },
            }
        },
        "/api/v1/publications": {
            "get": {
                "tags": ["Catalog"],
                "summary": "Поиск публикаций",
                "description": "Поиск по названию, аннотации и авторам. Пустой q возвращает весь каталог.",
                "operationId": "searchPublications",
                "parameters": [
                    {
                        "name": "q",
                        "in": "query",
                        "required": False,
                        "description": "Поисковый запрос (не менее 2 символов, если задан)",
                        "schema": {"type": "string", "example": "RAG"},
                    },
                    {
                        "name": "year_from",
                        "in": "query",
                        "required": False,
                        "description": "Нижняя граница года издания",
                        "schema": {"type": "integer", "example": 2020},
                    },
                    {
                        "name": "limit",
                        "in": "query",
                        "required": False,
                        "description": "Максимум записей (1–50)",
                        "schema": {"type": "integer", "default": 20, "minimum": 1, "maximum": 50},
                    },
                ],
                "responses": {
                    "200": {
                        "description": "Список публикаций",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/PublicationList"},
                            }
                        },
                    },
                    "422": {"$ref": "#/components/responses/ValidationError"},
                },
            }
        },
        "/api/v1/publications/{id}": {
            "get": {
                "tags": ["Catalog"],
                "summary": "Карточка публикации",
                "operationId": "getPublication",
                "parameters": [
                    {
                        "name": "id",
                        "in": "path",
                        "required": True,
                        "description": "Идентификатор публикации",
                        "schema": {"type": "string", "example": "PUB-001"},
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Публикация",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/Publication"},
                            }
                        },
                    },
                    "404": {"$ref": "#/components/responses/NotFound"},
                },
            }
        },
        "/api/v1/qa": {
            "post": {
                "tags": ["Q&A"],
                "summary": "Задать вопрос RAG-ассистенту",
                "operationId": "askQuestion",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/QaRequest"},
                            "example": {
                                "question": "Какие механизмы обеспечивают отказоустойчивость RAG при отказе GPU?"
                            },
                        }
                    },
                },
                "responses": {
                    "200": {
                        "description": "Ответ с цитатами",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/QaResponse"},
                            }
                        },
                    },
                    "422": {"$ref": "#/components/responses/ValidationError"},
                },
            }
        },
        "/api/v1/applications": {
            "get": {
                "tags": ["Applications"],
                "summary": "Список заявок",
                "operationId": "listApplications",
                "responses": {
                    "200": {
                        "description": "Заявки в фонд",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ApplicationList"},
                            }
                        },
                    }
                },
            },
            "post": {
                "tags": ["Applications"],
                "summary": "Подать заявку в фонд",
                "operationId": "createApplication",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/ApplicationCreate"},
                            "example": {
                                "title": "Архитектура отказоустойчивых RAG-систем",
                                "authors": "Насыров Р.В., Гиндуллин И.С.",
                                "doi": "10.15829/resilib-2026-01",
                                "reason": "Публикация соответствует тематике фонда",
                                "file_name": "article.pdf",
                            },
                        }
                    },
                },
                "responses": {
                    "201": {
                        "description": "Заявка создана",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ApplicationCreated"},
                            }
                        },
                    },
                    "422": {"$ref": "#/components/responses/ValidationError"},
                },
            },
        },
        "/api/v1/auth/login": {
            "post": {
                "tags": ["Auth"],
                "summary": "Демонстрационный вход",
                "operationId": "login",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/LoginRequest"},
                            "example": {
                                "email": "researcher@resilib.local",
                                "password": "resilib",
                            },
                        }
                    },
                },
                "responses": {
                    "200": {
                        "description": "Токен доступа",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/TokenResponse"},
                            }
                        },
                    },
                    "401": {"$ref": "#/components/responses/Unauthorized"},
                },
            }
        },
        "/api/v1/ingestion/upload": {
            "post": {
                "tags": ["Ingestion"],
                "summary": "Зарегистрировать PDF-задание",
                "operationId": "registerIngestion",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/IngestionRequest"},
                            "example": {"file_name": "article.pdf", "size_bytes": 1048576},
                        }
                    },
                },
                "responses": {
                    "202": {
                        "description": "Задание принято",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/IngestionJob"},
                            }
                        },
                    },
                    "422": {"$ref": "#/components/responses/ValidationError"},
                },
            }
        },
    },
    "components": {
        "schemas": {
            "Health": {
                "type": "object",
                "properties": {
                    "status": {"type": "string", "example": "ok"},
                    "service": {"type": "string", "example": "resilib-app"},
                },
            },
            "Publication": {
                "type": "object",
                "required": ["id", "title", "abstract", "authors", "year", "doi", "citations", "status"],
                "properties": {
                    "id": {"type": "string", "example": "PUB-001"},
                    "title": {
                        "type": "string",
                        "example": "Архитектура отказоустойчивых RAG-систем",
                    },
                    "abstract": {"type": "string"},
                    "authors": {"type": "string", "example": "Насыров Р.В., Гиндуллин И.С."},
                    "year": {"type": "integer", "example": 2026},
                    "doi": {"type": "string", "example": "10.15829/resilib-2026-01"},
                    "citations": {"type": "integer", "example": 48},
                    "status": {"type": "string", "example": "PUBLISHED"},
                },
            },
            "PublicationList": {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "items": {"$ref": "#/components/schemas/Publication"},
                    },
                    "count": {"type": "integer", "example": 1},
                },
            },
            "QaRequest": {
                "type": "object",
                "required": ["question"],
                "properties": {
                    "question": {
                        "type": "string",
                        "minLength": 5,
                        "example": "Что такое RAG-контур?",
                    }
                },
            },
            "Citation": {
                "type": "object",
                "properties": {
                    "publication_id": {"type": "string", "example": "PUB-001"},
                    "title": {"type": "string"},
                    "authors": {"type": "string"},
                    "year": {"type": "integer"},
                    "page": {"type": "integer", "example": 14},
                    "snippet": {"type": "string"},
                },
            },
            "QaResponse": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "answer": {"type": "string"},
                    "citations": {
                        "type": "array",
                        "items": {"$ref": "#/components/schemas/Citation"},
                    },
                    "confidence": {"type": "number", "format": "float", "example": 0.81},
                },
            },
            "ApplicationCreate": {
                "type": "object",
                "required": ["title", "authors", "doi", "reason", "file_name"],
                "properties": {
                    "title": {"type": "string", "example": "Новая публикация"},
                    "authors": {"type": "string", "example": "Иванов И.И."},
                    "doi": {"type": "string", "example": "10.15829/test-2026-01"},
                    "reason": {"type": "string", "example": "Соответствует тематике фонда"},
                    "file_name": {"type": "string", "example": "article.pdf"},
                },
            },
            "Application": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "example": "APP-D802C4F1"},
                    "title": {"type": "string"},
                    "authors": {"type": "string"},
                    "doi": {"type": "string"},
                    "reason": {"type": "string"},
                    "file_name": {"type": "string"},
                    "status": {"type": "string", "example": "SUBMITTED"},
                    "created_at": {"type": "string", "format": "date-time"},
                },
            },
            "ApplicationCreated": {
                "type": "object",
                "properties": {"application": {"$ref": "#/components/schemas/Application"}},
            },
            "ApplicationList": {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "items": {"$ref": "#/components/schemas/Application"},
                    }
                },
            },
            "LoginRequest": {
                "type": "object",
                "required": ["email", "password"],
                "properties": {
                    "email": {"type": "string", "example": "researcher@resilib.local"},
                    "password": {"type": "string", "example": "resilib"},
                },
            },
            "TokenResponse": {
                "type": "object",
                "properties": {
                    "token": {"type": "string"},
                    "role": {"type": "string", "example": "RESEARCHER"},
                    "email": {"type": "string"},
                },
            },
            "IngestionRequest": {
                "type": "object",
                "required": ["file_name", "size_bytes"],
                "properties": {
                    "file_name": {"type": "string", "example": "article.pdf"},
                    "size_bytes": {"type": "integer", "example": 1048576},
                },
            },
            "IngestionJob": {
                "type": "object",
                "properties": {
                    "job": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string", "example": "JOB-1234ABCD"},
                            "file_name": {"type": "string"},
                            "size_bytes": {"type": "integer"},
                            "status": {"type": "string", "example": "PENDING"},
                            "created_at": {"type": "string", "format": "date-time"},
                        },
                    }
                },
            },
            "Error": {
                "type": "object",
                "properties": {
                    "error": {
                        "type": "object",
                        "properties": {
                            "code": {"type": "string", "example": "validation_error"},
                            "message": {"type": "string"},
                            "details": {"type": "object"},
                        },
                    }
                },
            },
        },
        "responses": {
            "ValidationError": {
                "description": "Ошибка валидации",
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/Error"},
                        "example": {
                            "error": {
                                "code": "validation_error",
                                "message": "Введите минимум 2 символа для поиска",
                                "details": {"field": "q"},
                            }
                        },
                    }
                },
            },
            "NotFound": {
                "description": "Объект не найден",
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/Error"},
                    }
                },
            },
            "Unauthorized": {
                "description": "Неверный email или пароль",
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/Error"},
                    }
                },
            },
        },
    },
}
