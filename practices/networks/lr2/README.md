# Лабораторная работа №2 — микросервисная структура ResiliLib

## Что внутри

- **5 сервисов** с отдельными процессами, портами, Swagger и базами:
  - IAM — `:8031`
  - Catalog — `:8032`
  - Q&A — `:8033`
  - Applications — `:8034`
  - Ingestion — `:8035`
- **API Gateway** — `:8030`: единая точка входа и страница со ссылками на Swagger.
- **SQL-схемы** пяти баз: `sql/01_iam_service.sql` … `sql/05_review_service.sql`, всего 23 таблицы.
- **ERD** и схема структуры: `assets/database_schemas_erd.png`, `assets/microservices_structure.png`.

## Запуск

```bash
cd practices/networks/lr2/app
python run_all.py
```

Или двойной щелчок по `start.bat`.

- **Gateway:** http://127.0.0.1:8030/
- **Swagger-навигатор:** http://127.0.0.1:8030/docs
- **Swagger сервисов:** `:8031/docs` … `:8035/docs`

Порты 8030–8035 не конфликтуют с PZ7–PZ11.

## Что показать

1. Открыть Gateway — пять карточек сервисов.
2. Открыть Swagger IAM: `POST /api/v1/auth/login` с demo-пользователем.
3. Открыть Swagger Catalog: `GET /api/v1/publications?q=RAG`.
4. Показать, что Q&A вызывает каталог по HTTP, а не читает его БД.
5. Проверить те же запросы через Gateway на `:8030`.

Demo-пользователь: `researcher@resilib.local` / `resilib`.

## Отчёт

- [`report/Сети_ЛР2_Микросервисы_Гиндуллин.docx`](report/Сети_ЛР2_Микросервисы_Гиндуллин.docx)
- [`report/Сети_ЛР2_Микросервисы_Гиндуллин.pdf`](report/Сети_ЛР2_Микросервисы_Гиндуллин.pdf)

## Состав кода

```
app/
  gateway.py            API Gateway :8030
  iam_service.py        IAM :8031
  catalog_service.py    Catalog :8032
  qa_service.py         Q&A :8033
  applications_service.py Applications :8034
  ingestion_service.py  Ingestion :8035
  _shared/              общий runtime, ошибки, спецификации
  web/                  landing, docs, Swagger
  run_all.py            запуск всех процессов
sql/                    DDL пяти баз
assets/                 ERD и схема структуры
```

Демонстрационные сервисы используют SQLite, а DDL-скрипты — PostgreSQL-целевые схемы.
