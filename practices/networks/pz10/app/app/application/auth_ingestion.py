# -*- coding: utf-8 -*-
"""Демонстрационная аутентификация и регистрация ingestion-задач."""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from uuid import uuid4

from app.infrastructure.repositories import IngestionRepository, UserRepository
from app.shared.errors import AuthError, ValidationError


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    def login(self, email: str, password: str) -> dict:
        user = self._users.get_by_email((email or "").strip().lower())
        if user is None:
            raise AuthError("Неверный email или пароль")
        digest = hashlib.sha256((password or "").encode("utf-8")).hexdigest()
        if digest != user["password_hash"]:
            raise AuthError("Неверный email или пароль")
        return {"token": uuid4().hex, "role": user["role"], "email": user["email"]}


class IngestionService:
    def __init__(self, jobs: IngestionRepository) -> None:
        self._jobs = jobs

    def register(self, file_name: str, size_bytes: int) -> dict:
        name = (file_name or "").strip()
        if not name.lower().endswith(".pdf"):
            raise ValidationError("Поддерживаются только PDF-файлы", details={"field": "file_name"})
        if size_bytes <= 0 or size_bytes > 50 * 1024 * 1024:
            raise ValidationError("Размер PDF должен быть от 1 байта до 50 МБ")
        job = {
            "id": "JOB-" + uuid4().hex[:8].upper(),
            "file_name": name,
            "size_bytes": size_bytes,
            "status": "PENDING",
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        return self._jobs.create(job)
