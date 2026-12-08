# -*- coding: utf-8 -*-
"""Доменные модели приложения."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Publication:
    id: str
    title: str
    abstract: str
    authors: str
    year: int
    doi: str
    citations: int
    status: str = "PUBLISHED"


@dataclass(frozen=True, slots=True)
class Application:
    id: str
    title: str
    authors: str
    doi: str
    reason: str
    file_name: str
    status: str
    created_at: str
