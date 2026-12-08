# -*- coding: utf-8 -*-
"""Настройки приложения Event Planner API."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    mongo_url: str = "mongodb://localhost:27017"
    mongo_db: str = "event_planner"
    use_memory: bool = False
    app_name: str = "Event Planner API"
    secret_key: str = "change-me"

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            mongo_url=os.getenv("MONGODB_URL", "mongodb://localhost:27017"),
            mongo_db=os.getenv("MONGODB_DB", "event_planner"),
            use_memory=os.getenv("USE_IN_MEMORY", "0").lower() in {"1", "true", "yes"},
            app_name=os.getenv("APP_NAME", "Event Planner API"),
            secret_key=os.getenv("SECRET_KEY", "change-me"),
        )
