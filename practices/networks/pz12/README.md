# ПЗ №12 — Docker: Event Planner API

## Отчёт

- [`report/Сети_ПЗ12_Docker_Гиндуллин.docx`](report/Сети_ПЗ12_Docker_Гиндуллин.docx) — 12 страниц, ГОСТ 7.32-2017;
- [`report/Сети_ПЗ12_Docker_Гиндуллин.pdf`](report/Сети_ПЗ12_Docker_Гиндуллин.pdf) — PDF.

## Приложение

[`app/`](app/) — FastAPI + MongoDB:

- `Dockerfile` — образ `python:3.12-slim`, non-root, healthcheck;
- `docker-compose.yml` — сервисы `api` и `mongo`, том `mongo_data`;
- 8 тестов pytest;
- Swagger: http://localhost:8080/docs.

## Запуск

```bat
cd app
copy .env.example .env
docker compose up -d --build
```

Если Docker не установлен, `start.bat` запустит локальный режим с in-memory репозиторием:

```bat
cd app
start.bat
```

## Тесты

```bat
cd app
run_tests.bat
```

Ожидается `8 passed`.
