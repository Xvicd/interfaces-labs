# Как показать преподавателю Swagger и запросы

## 1. Запустить приложение

```bash
cd codebase
python run.py
```

В консоли появится:

```text
ResiliLib app: http://127.0.0.1:8010
```

## 2. Открыть Swagger UI

В браузере: **http://127.0.0.1:8010/docs**

Это настоящий Swagger UI, подключённый локально из `app/web/swagger/`. Интернет не нужен.

## 3. Показать GET-запрос

1. Раскрыть **Catalog → GET /api/v1/publications**.
2. Нажать **Try it out**.
3. В поле `q` ввести `RAG`, в `year_from` — `2020`, `limit` — `20`.
4. Нажать **Execute**.
5. Показать в блоке **Responses**:
   - **Curl** — готовая команда запроса;
   - **Request URL** — фактический URL;
   - **Code 200**;
   - **Response body** — JSON с публикацией `PUB-001`.

Быстрый вариант для показа: открыть
`http://127.0.0.1:8010/docs?execute=1#/Catalog/searchPublications` —
страница сама раскроет метод и нажмёт Execute.

## 4. Показать POST-запрос

1. Раскрыть **Q&A → POST /api/v1/qa**.
2. **Try it out**.
3. Вставить тело:

```json
{
  "question": "Что такое RAG-контур?"
}
```

4. **Execute** → показать `200` и `answer` с `citations`.

Аналогично **Applications → POST /api/v1/applications**:

```json
{
  "title": "Архитектура отказоустойчивых RAG-систем",
  "authors": "Насыров Р.В., Гиндуллин И.С.",
  "doi": "10.15829/resilib-2026-01",
  "reason": "Публикация соответствует тематике фонда",
  "file_name": "article.pdf"
}
```

Ожидаемый ответ: `201 Created`, `status: SUBMITTED`, номер `APP-...`.

## 5. Показать спецификацию OpenAPI

Открыть **http://127.0.0.1:8010/openapi.json** — там JSON OpenAPI 3.0.3 со всеми 7 маршрутами и схемами. Это тот же файл, из которого Swagger UI строит страницу `/docs`.

## 6. Если преподаватель просит запросы из консоли

```bash
curl "http://127.0.0.1:8010/api/v1/publications?q=RAG"

curl -X POST http://127.0.0.1:8010/api/v1/qa \
  -H "Content-Type: application/json" \
  -d '{"question":"Что такое RAG-контур?"}'

curl -X POST http://127.0.0.1:8010/api/v1/applications \
  -H "Content-Type: application/json" \
  -d '{"title":"Новая статья","authors":"Иванов И.И.","doi":"10.15829/test-2026-01","reason":"Соответствует тематике фонда","file_name":"article.pdf"}'
```

## 7. Что сказать преподавателю

> API описан в OpenAPI 3.0.3, документация поднимается самим приложением по `/docs`. Swagger UI подключён локально, поэтому запросы можно выполнять прямо на занятии без интернета. Вот выполнение GET `/api/v1/publications`: Swagger показывает сформированный `curl`, URL, код `200` и реальный JSON из SQLite. POST `/api/v1/qa` и POST `/api/v1/applications` проверяются так же — с телом запроса и ответом `200/201`.

## 8. Проверка перед показом

```bash
python -m unittest discover -s tests -v   # 7 тестов, OK
python -m compileall -q app tests         # без ошибок
```
