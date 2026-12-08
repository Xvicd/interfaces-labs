# -*- coding: utf-8 -*-
"""Простые проверки входных данных."""

from __future__ import annotations

import re

from .errors import ValidationError

DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")


def require_text(value: object, field: str, *, min_len: int = 1, max_len: int = 2000) -> str:
    text = str(value or "").strip()
    if len(text) < min_len:
        raise ValidationError(f"Поле «{field}» обязательно", details={"field": field})
    if len(text) > max_len:
        raise ValidationError(f"Поле «{field}» слишком длинное", details={"field": field})
    return text


def require_doi(value: object) -> str:
    doi = str(value or "").strip()
    if not DOI_RE.match(doi):
        raise ValidationError("DOI должен иметь формат 10.xxxx/...", details={"field": "doi"})
    return doi
