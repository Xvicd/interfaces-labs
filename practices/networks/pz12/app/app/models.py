# -*- coding: utf-8 -*-
"""Pydantic-модели API."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserSignup(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class EventCreate(BaseModel):
    title: str = Field(min_length=2, max_length=120)
    date: datetime
    location: str = Field(min_length=2, max_length=200)
    description: str = Field(default="", max_length=1000)
    owner_email: EmailStr


class EventOut(EventCreate):
    id: str
    created_at: datetime


class UserOut(BaseModel):
    email: EmailStr


class MessageOut(BaseModel):
    message: str
