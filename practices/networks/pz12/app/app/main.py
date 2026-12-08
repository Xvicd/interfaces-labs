# -*- coding: utf-8 -*-
"""Event Planner API — учебное приложение для ПЗ №12 (Docker)."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status

from .config import Settings
from .models import EventCreate, EventOut, MessageOut, UserLogin, UserOut, UserSignup
from .repository import MemoryRepository, MongoRepository, Repository
from .security import hash_password, verify_password


def create_app(repository: Repository | None = None, settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        repo = repository
        if repo is None:
            repo = MemoryRepository() if settings.use_memory else MongoRepository(settings)
        await repo.init()
        app.state.repo = repo
        yield
        await repo.close()

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="Учебный API планировщика событий: FastAPI + MongoDB + Docker Compose.",
        lifespan=lifespan,
    )

    def get_repo(request: Request) -> Repository:
        return request.app.state.repo

    @app.get("/", summary="Сведения о сервисе")
    async def root() -> dict[str, str]:
        return {"service": "event-planner-api", "version": "1.0.0", "docs": "/docs"}

    @app.get("/health", summary="Проверка состояния")
    async def health(repo: Repository = Depends(get_repo)) -> dict[str, str]:
        return {"status": "ok", "repository": getattr(repo, "kind", "unknown")}

    @app.post("/user/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED,
              summary="Регистрация пользователя")
    async def signup(payload: UserSignup, repo: Repository = Depends(get_repo)) -> UserOut:
        created = await repo.create_user(payload.email, hash_password(payload.password))
        if not created:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail="Пользователь с таким email уже существует")
        return UserOut(email=payload.email)

    @app.post("/user/login", response_model=MessageOut, summary="Вход пользователя")
    async def login(payload: UserLogin, repo: Repository = Depends(get_repo)) -> MessageOut:
        user = await repo.get_user(payload.email)
        if user is None or not verify_password(payload.password, user["password_hash"]):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail="Неверный email или пароль")
        return MessageOut(message="Login successful")

    @app.get("/event/", response_model=list[EventOut], summary="Список событий")
    async def list_events(repo: Repository = Depends(get_repo)) -> list[EventOut]:
        return [EventOut(**event) for event in await repo.list_events()]

    @app.post("/event/", response_model=EventOut, status_code=status.HTTP_201_CREATED,
              summary="Создание события")
    async def create_event(payload: EventCreate, repo: Repository = Depends(get_repo)) -> EventOut:
        owner = await repo.get_user(payload.owner_email)
        if owner is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Сначала зарегистрируйте владельца события")
        data = payload.model_dump()
        data["owner_email"] = str(payload.owner_email).lower()
        return EventOut(**await repo.create_event(data))

    @app.get("/event/{event_id}", response_model=EventOut, summary="Событие по id")
    async def get_event(event_id: str, repo: Repository = Depends(get_repo)) -> EventOut:
        event = await repo.get_event(event_id)
        if event is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Событие не найдено")
        return EventOut(**event)

    @app.delete("/event/{event_id}", status_code=status.HTTP_204_NO_CONTENT,
                summary="Удаление события")
    async def delete_event(event_id: str, repo: Repository = Depends(get_repo)) -> Response:
        deleted = await repo.delete_event(event_id)
        if not deleted:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Событие не найдено")
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return app


app = create_app()
