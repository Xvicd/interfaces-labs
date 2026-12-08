# PZ7 — отдельные сервисы ResiliLib

Версия практики **до объединения**: три самостоятельных HTTP-сервиса, у каждого свой порт, своя SQLite и свой Swagger UI.

## Запуск

```bash
cd practices/networks/pz7
python run_all.py
```

Открыть:

- **Landing:** http://127.0.0.1:8007/
- **Catalog Swagger:** http://127.0.0.1:8007/docs
- **Q&A Swagger:** http://127.0.0.1:8008/docs
- **Applications Swagger:** http://127.0.0.1:8009/docs

## Что показать

1. В Catalog Swagger: `GET /api/v1/publications` → Try it out → `q=RAG` → Execute.
2. В Q&A Swagger: `POST /api/v1/qa` → тело `{"question":"Что такое RAG-контур?"}` → Execute.
3. В Applications Swagger: `POST /api/v1/applications` с телом заявки → Execute.

Q&A не читает БД каталога: он вызывает Catalog Service по HTTP. Это видно по архитектуре — сервисы ещё не объединены.

## Состав

| Файл | Назначение |
|---|---|
| `catalog_service.py` | каталог, порт 8007 |
| `qa_service.py` | Q&A, порт 8008, HTTP-вызов каталога |
| `applications_service.py` | заявки, порт 8009 |
| `run_all.py` | запуск трёх процессов |
| `web/index.html` | страница со ссылками на Swagger |
| `data/` | SQLite, создаётся при запуске |

## Отчёт

Отдельного DOCX по PZ7 в исходных материалах не было: это рабочая версия «до объединения». Архитектурное продолжение и полный отчёт — в [`../pz9/`](../pz9/).
