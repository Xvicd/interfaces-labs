# PZ10 — интерфейс пользователя на Jinja2

Версия ResiliLib с **серверным рендерингом Jinja2**: каталог, карточка публикации, Q&A и форма заявки собираются из шаблонов, а не из клиентского JavaScript.

## Запуск

```bash
cd practices/networks/pz10/app
python run.py
```

Или двойной щелчок по `start.bat`.

- **Приложение:** http://127.0.0.1:8021/
- **Swagger API:** http://127.0.0.1:8021/docs
- **OpenAPI:** http://127.0.0.1:8021/openapi.json

Jinja2 и MarkupSafe лежат в `app/vendor`, поэтому установка пакетов и интернет не нужны.

## Страницы

| Маршрут | Шаблон | Что показывает |
|---|---|---|
| `GET /` | `catalog.html` | каталог и поиск |
| `GET /publications/{id}` | `publication.html` | карточка статьи |
| `GET /qa` | `qa.html` | форма вопроса |
| `POST /qa` | `qa.html` | ответ и цитаты |
| `GET /applications/new` | `application.html` | форма заявки |
| `POST /applications` | `application_success.html` | номер заявки |

## Проверка

```bash
cd app
python -m unittest discover -s tests -v   # 12 тестов
python -m compileall -q app tests
```

## Отчёт

- [`report/Сети_ПЗ10_UI_Jinja_Гиндуллин.docx`](report/Сети_ПЗ10_UI_Jinja_Гиндуллин.docx)
- [`report/Сети_ПЗ10_UI_Jinja_Гиндуллин.pdf`](report/Сети_ПЗ10_UI_Jinja_Гиндуллин.pdf)

## Состав

```
app/
  app/
    main.py         HTTP-сервер, разбор форм
    pages.py        выбор шаблона и контекст
    api/            JSON API и Swagger
    application/    сценарии
    domain/         модели
    infrastructure/ SQLite и репозитории
    web/
      templates/    base.html + дочерние шаблоны
      pages.css     стили страниц
      app.css       общие стили
      swagger/      локальный Swagger UI
  vendor/           Jinja2 + MarkupSafe
  data/seed.json
  tests/            12 тестов
```
