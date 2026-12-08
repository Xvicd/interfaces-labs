# -*- coding: utf-8 -*-
"""LR2: IAM-сервис (порт 8031)."""
from __future__ import annotations

import hashlib
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from _shared.data import connect  # noqa: E402
from _shared.errors import AppError  # noqa: E402
from _shared.runtime import Service, run  # noqa: E402
from _shared.specs import spec  # noqa: E402

PORT = int(os.getenv("LR2_IAM_PORT", "8031"))
DB = BASE / "data" / "iam.db"
DEMO_EMAIL = "researcher@resilib.local"
DEMO_PASSWORD_HASH = hashlib.sha256(b"resilib").hexdigest()


class AuthError(AppError):
    status_code = 401
    code = "unauthorized"


def init_db() -> None:
    with connect(DB) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL, role TEXT NOT NULL,
            is_active INTEGER NOT NULL DEFAULT 1
        );
        """)
        conn.execute(
            "INSERT OR IGNORE INTO users (id, email, password_hash, role) VALUES (?, ?, ?, ?)",
            ("USR-001", DEMO_EMAIL, DEMO_PASSWORD_HASH, "RESEARCHER"),
        )
        conn.commit()


init_db()


def handle(method: str, path: str, query: dict, body: dict) -> tuple[int, dict]:
    if method == "GET" and path == "/health":
        return 200, {"status": "ok", "service": "iam", "version": "LR2"}
    if method == "POST" and path == "/api/v1/auth/login":
        email = str(body.get("email", "")).strip().lower()
        password = str(body.get("password", ""))
        with connect(DB) as conn:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if row is None or not row["is_active"]:
            raise AuthError("Неверный email или пароль")
        digest = hashlib.sha256(password.encode("utf-8")).hexdigest()
        if digest != row["password_hash"]:
            raise AuthError("Неверный email или пароль")
        return 200, {
            "token": uuid4().hex,
            "role": row["role"],
            "email": row["email"],
            "issued_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
    raise AuthError(f"Маршрут {method} {path} не найден")


service = Service(
    name="LR2 IAM",
    port=PORT,
    handler=handle,
    spec=spec(
        "LR2 IAM Service",
        "Аутентификация и роли RBAC. Отдельная БД resilib_iam_db.",
        {
            "/health": {"get": {"summary": "Проверка сервиса", "responses": {"200": {"description": "OK"}}}},
            "/api/v1/auth/login": {
                "post": {
                    "summary": "Вход по email и паролю",
                    "requestBody": {"required": True, "content": {"application/json": {"schema": {
                        "type": "object", "required": ["email", "password"],
                        "properties": {
                            "email": {"type": "string", "example": DEMO_EMAIL},
                            "password": {"type": "string", "example": "resilib"},
                        },
                    }}}},
                    "responses": {"200": {"description": "Токен"}, "401": {"description": "Ошибка входа"}},
                }
            },
        },
        {},
    ),
    web_dir=BASE / "web",
)

if __name__ == "__main__":
    run(service)
