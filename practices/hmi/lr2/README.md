# HMI LR2 — прототип и тестирование

## Отчёт

[`ЧМИ_ЛР2_Прототип_и_тестирование_Гиндуллин.docx`](ЧМИ_ЛР2_Прототип_и_тестирование_Гиндуллин.docx)

## Запуск прототипа

Двойной щелчок по [`start.bat`](start.bat) — он сначала запускает 6 тестов и анализ логов, затем открывает прототип:

```bat
python run.py
```

Откроется http://127.0.0.1:8040/resilib_prototype.html

Только тесты, без запуска сайта — [`run_tests.bat`](run_tests.bat).

## Логи

При запуске `start.bat` логи собираются автоматически в [`logs/`](logs/):

- `test_run.log` — вывод тестов;
- `events.jsonl` — события интерфейса из браузера;
- `http.log` — HTTP-запросы;
- `log_analysis.txt`, `scenario_stats.csv` — анализ.

## Проверка перед преподавателем

```text
run_tests.bat
```

Или:

```bat
python -m unittest -v test_prototype.py
python analyze_logs.py
```

Ожидается **6 тестов, OK** и таблица средних по S1–S3.

Подробный сценарий показа: [`TESTING.md`](TESTING.md).

## Состав

- `resilib_prototype.html` — интерактивный прототип (E1–E7, Д1–Д5);
- `event_logger.js`, `event_logger.css` — журнал событий и таймер;
- `test_logs.jsonl` — тестовые прогоны;
- `scenario_stats.csv` — статистика;
- `test_prototype.py` — автопроверка структуры и данных;
- `analyze_logs.py` — анализ JSONL без внешних зависимостей.
