# -*- coding: utf-8 -*-
"""Настройки приложения."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]


@dataclass(frozen=True, slots=True)
class Settings:
    host: str = os.getenv("RESILIB_HOST", "127.0.0.1")
    port: int = int(os.getenv("PZ11_PORT", "8022"))
    db_path: Path = Path(os.getenv("RESILIB_DB", str(BASE_DIR / "data" / "resilib.db")))
    web_dir: Path = BASE_DIR / "app" / "web"
    template_dir: Path = BASE_DIR / "app" / "web" / "templates"
    vendor_dir: Path = BASE_DIR / "vendor"
    seed_path: Path = BASE_DIR / "data" / "seed.json"
    debug: bool = os.getenv("RESILIB_DEBUG", "0") == "1"


settings = Settings()

