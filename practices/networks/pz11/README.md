# PZ11 — тестирование комплекса компонентов API

Версия ResiliLib с полным набором тестов: unit-тесты сценариев, тесты Jinja-страниц и интеграционные HTTP-тесты API.

## Запуск приложения

```bash
cd practices/networks/pz11/app
python run.py
```

- **Приложение:** http://127.0.0.1:8022/
- **Swagger API:** http://127.0.0.1:8022/docs
- **OpenAPI:** http://127.0.0.1:8022/openapi.json

## Запуск тестов

```bash
cd app
python -m unittest discover -s tests -v
```

Ожидается **30 тестов, OK**:

- 7 unit-тестов сценариев;
- 5 тестов Jinja-страниц;
- 18 интеграционных API-тестов (реальный HTTP-сервер, временная SQLite).

## Отчёт

- [`report/Сети_ПЗ11_Тестирование_API_Гиндуллин.docx`](report/Сети_ПЗ11_Тестирование_API_Гиндуллин.docx)
- [`report/Сети_ПЗ11_Тестирование_API_Гиндуллин.pdf`](report/Сети_ПЗ11_Тестирование_API_Гиндуллин.pdf)

## Состав

```
app/
  app/            приложение PZ10/PZ11
  tests/
    test_services.py  unit-тесты
    test_pages.py     Jinja-страницы
    test_api.py       HTTP-интеграция
  vendor/         Jinja2 + MarkupSafe
  data/seed.json
```

`test_api.py` сам поднимает приложение на свободном порту и удаляет временную БД после тестов.
