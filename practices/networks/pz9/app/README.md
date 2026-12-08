# ResiliLib — рабочее приложение ПЗ№9

Учебное приложение по практическому занятию №9 «Создание структуры приложения с компонентами кодовой базы».

Приложение реализует интерфейс электронной библиотеки ResiliLib и работает без внешних зависимостей: Python 3.11+, стандартная библиотека, SQLite.

## Запуск

```bash
python run.py
```

Открыть: http://127.0.0.1:8010

Демо-пользователь: `researcher@resilib.local` / `resilib`.

## Проверка

```bash
python -m unittest discover -s tests -v
python -m compileall -q app tests
```

## Swagger / OpenAPI

- http://127.0.0.1:8010/docs — интерактивная документация Swagger UI;
- http://127.0.0.1:8010/openapi.json — спецификация OpenAPI 3.0.3.

Swagger UI подключён локально (`app/web/swagger/`), интернет для показа не нужен. В `/docs` нужно раскрыть метод, нажать **Try it out**, заполнить параметры и нажать **Execute** — в блоке Responses появятся `Curl`, `Request URL`, код ответа и тело JSON.

## Структура

```
app/
  api/router.py              # HTTP-маршруты и JSON-контракты
  application/               # сценарии (use cases)
    catalog_service.py
    qa_service.py
    application_service.py
    auth_ingestion.py
  domain/models.py           # доменные модели
  infrastructure/            # SQLite и репозитории
    db.py
    repositories.py
  shared/                    # ошибки и валидация
  web/                       # HTML/CSS/JS интерфейса
  config.py
  main.py                    # HTTP-сервер
data/seed.json               # демонстрационные публикации
tests/test_services.py       # 7 unit-тестов сценариев
```

## API

| Метод | Маршрут | Назначение |
|---|---|---|
| GET | `/health` | проверка работоспособности |
| GET | `/api/v1/publications?q=RAG` | поиск публикаций |
| GET | `/api/v1/publications/{id}` | карточка публикации |
| POST | `/api/v1/qa` | вопрос RAG-ассистенту |
| POST | `/api/v1/applications` | подача заявки в фонд |
| GET | `/api/v1/applications` | список заявок |
| POST | `/api/v1/auth/login` | демонстрационный вход |
| POST | `/api/v1/ingestion/upload` | регистрация PDF-задания |

## Компоненты интерфейса

- шапка и навигация `Каталог / Интеллект Q&A / + Заявка в фонд`;
- каталог: поиск, карточки, панель статьи, PDF-просмотрщик;
- Q&A: поле вопроса, ответ, цитаты источников;
- диалог заявки: четыре поля и прикрепление PDF;
- состояния загрузки, успеха и ошибок.
