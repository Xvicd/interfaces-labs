# Event Planner API — ПЗ №12

Учебное FastAPI-приложение для практической работы по Docker:
API планировщика событий + MongoDB + `docker-compose`.

## Состав

```text
app/
  main.py          FastAPI-приложение и маршруты
  config.py        настройки из переменных среды
  models.py        Pydantic-модели
  repository.py    MemoryRepository / MongoRepository
  security.py      PBKDF2-хеширование паролей
tests/
  test_api.py      8 тестов на in-memory репозитории
Dockerfile
docker-compose.yml
.env.example
requirements.txt
```

## Запуск через Docker

```bat
copy .env.example .env
docker compose up -d --build
docker compose ps
```

Проверка:

```bat
curl http://localhost:8080/health
curl http://localhost:8080/event/
```

Swagger UI:

```text
http://localhost:8080/docs
```

Остановка:

```bat
docker compose down
```

Удалить и данные MongoDB:

```bat
docker compose down -v
```

## Локальный запуск без Docker

```bat
python -m pip install -r requirements.txt
set USE_IN_MEMORY=1
python -m uvicorn app.main:app --reload --port 8080
```

`USE_IN_MEMORY=1` включает репозиторий в памяти — MongoDB не нужна.

## Тесты

```bat
python -m pytest -q
```

Ожидается `8 passed`.

## Сценарий проверки

1. `POST /user/signup` — регистрация владельца.
2. `POST /event/` — создание события.
3. `GET /event/` — список событий.
4. `GET /event/{id}` — событие по id.
5. `DELETE /event/{id}` — удаление.
6. `POST /user/login` — проверка пароля.

Пример:

```bat
curl -X POST http://localhost:8080/user/signup ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"student@example.com\",\"password\":\"strong!!!\"}"
```

```bat
curl -X POST http://localhost:8080/event/ ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Docker workshop\",\"date\":\"2026-12-15T10:00:00Z\",\"location\":\"UUST\",\"description\":\"Compose demo\",\"owner_email\":\"student@example.com\"}"
```
