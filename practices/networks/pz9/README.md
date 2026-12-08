# PZ9 — объединённое приложение ResiliLib

Финальная версия: три сценария собраны в одну кодовую базу, один процесс, одна SQLite и **один Swagger UI**.

## Запуск

```bash
cd practices/networks/pz9/app
python run.py
```

Открыть:

- **Приложение:** http://127.0.0.1:8010/
- **Swagger UI:** http://127.0.0.1:8010/docs
- **OpenAPI:** http://127.0.0.1:8010/openapi.json

## Что показать

1. Каталог: поиск `RAG`, карточка `PUB-001`.
2. Q&A: вопрос «Что такое RAG-контур?», ответ с цитатой.
3. Заявка: заполнить диалог и отправить, получить `APP-...`.
4. Swagger: `GET /api/v1/publications` → Try it out → Execute; показать `Curl`, `200`, JSON.
5. Сказать: в PZ9 сервисы объединены в один процесс, поэтому Swagger один.

## Отчёт

- [`report/Сети_ПЗ9_Структура_приложения_Гиндуллин.docx`](report/Сети_ПЗ9_Структура_приложения_Гиндуллин.docx) — 18 страниц, ГОСТ 7.32-2017.
- [`report/Сети_ПЗ9_Структура_приложения_Гиндуллин.pdf`](report/Сети_ПЗ9_Структура_приложения_Гиндуллин.pdf) — PDF.
- [`SWAGGER.md`](SWAGGER.md) — пошаговый показ Swagger преподавателю.

## Проверка

```bash
cd app
python -m unittest discover -s tests -v   # 7 тестов
python -m compileall -q app tests
```
