# -*- coding: utf-8 -*-
"""Репозитории: память для тестов и MongoDB для Docker."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Protocol

from .config import Settings


class Repository(Protocol):
    async def init(self) -> None: ...
    async def close(self) -> None: ...
    async def create_user(self, email: str, password_hash: str) -> bool: ...
    async def get_user(self, email: str) -> dict[str, Any] | None: ...
    async def create_event(self, data: dict[str, Any]) -> dict[str, Any]: ...
    async def list_events(self) -> list[dict[str, Any]]: ...
    async def get_event(self, event_id: str) -> dict[str, Any] | None: ...
    async def delete_event(self, event_id: str) -> bool: ...


class MemoryRepository:
    """In-memory реализация для pytest и локального запуска без MongoDB."""

    kind = "memory"

    def __init__(self) -> None:
        self.users: dict[str, str] = {}
        self.events: dict[str, dict[str, Any]] = {}

    async def init(self) -> None:
        return None

    async def close(self) -> None:
        return None

    async def create_user(self, email: str, password_hash: str) -> bool:
        normalized = email.lower()
        if normalized in self.users:
            return False
        self.users[normalized] = password_hash
        return True

    async def get_user(self, email: str) -> dict[str, Any] | None:
        normalized = email.lower()
        if normalized not in self.users:
            return None
        return {"email": normalized, "password_hash": self.users[normalized]}

    async def create_event(self, data: dict[str, Any]) -> dict[str, Any]:
        event = dict(data)
        event["id"] = uuid.uuid4().hex
        event["created_at"] = datetime.now(timezone.utc)
        self.events[event["id"]] = event
        return event

    async def list_events(self) -> list[dict[str, Any]]:
        return sorted(self.events.values(), key=lambda item: item["date"])

    async def get_event(self, event_id: str) -> dict[str, Any] | None:
        return self.events.get(event_id)

    async def delete_event(self, event_id: str) -> bool:
        return self.events.pop(event_id, None) is not None


class MongoRepository:
    """MongoDB-репозиторий для docker-compose."""

    kind = "mongodb"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client: Any = None
        self.db: Any = None

    async def init(self) -> None:
        from motor.motor_asyncio import AsyncIOMotorClient

        self.client = AsyncIOMotorClient(self.settings.mongo_url, serverSelectionTimeoutMS=5000)
        await self.client.admin.command("ping")
        self.db = self.client[self.settings.mongo_db]
        await self.db.users.create_index("email", unique=True)
        await self.db.events.create_index("id", unique=True)
        await self.db.events.create_index("date")

    async def close(self) -> None:
        if self.client is not None:
            self.client.close()

    async def create_user(self, email: str, password_hash: str) -> bool:
        from pymongo.errors import DuplicateKeyError

        try:
            await self.db.users.insert_one({"email": email.lower(), "password_hash": password_hash})
            return True
        except DuplicateKeyError:
            return False

    async def get_user(self, email: str) -> dict[str, Any] | None:
        return await self.db.users.find_one({"email": email.lower()}, {"_id": 0})

    async def create_event(self, data: dict[str, Any]) -> dict[str, Any]:
        event = dict(data)
        event["id"] = uuid.uuid4().hex
        event["created_at"] = datetime.now(timezone.utc)
        await self.db.events.insert_one(event)
        event.pop("_id", None)
        return event

    async def list_events(self) -> list[dict[str, Any]]:
        cursor = self.db.events.find({}, {"_id": 0}).sort("date", 1)
        return await cursor.to_list(length=100)

    async def get_event(self, event_id: str) -> dict[str, Any] | None:
        return await self.db.events.find_one({"id": event_id}, {"_id": 0})

    async def delete_event(self, event_id: str) -> bool:
        result = await self.db.events.delete_one({"id": event_id})
        return result.deleted_count == 1
