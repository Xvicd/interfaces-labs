# ResiliLib PZ10 — Jinja UI

Серверное приложение с Jinja2-шаблонами. Запуск:

```bash
python run.py
```

Приложение: http://127.0.0.1:8021/
Swagger API: http://127.0.0.1:8021/docs

Проверка:

```bash
python -m unittest discover -s tests -v
```

Jinja2 и MarkupSafe находятся в `vendor/`, внешние пакеты не требуются.
