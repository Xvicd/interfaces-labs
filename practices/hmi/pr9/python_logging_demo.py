# -*- coding: utf-8 -*-
"""Демонстрация встроенного модуля logging для ПЗ№9."""
import logging
import os

BASE = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.join(BASE, "thecode.log")

logger = logging.getLogger("resilib")
logger.setLevel(logging.DEBUG)
logger.handlers.clear()

file_log = logging.FileHandler(LOG_PATH, encoding="utf-8")
console_out = logging.StreamHandler()
formatter = logging.Formatter(
    "%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
file_log.setFormatter(formatter)
console_out.setFormatter(formatter)
logger.addHandler(file_log)
logger.addHandler(console_out)

logger.debug("Запуск демонстрационного модуля ResiliLib")
logger.info("Открыт экран каталога публикаций")
logger.info("Выполнен гибридный поиск: HNSW + FTS / RRF")
logger.debug("Найдено публикаций: 24, сортировка по RRF")
logger.warning("Similarity Threshold снижен до 0.62")
logger.info("Пользователь открыл карточку публикации #1")
logger.debug("Запрошен PDF: article_1.pdf, страница 14")

try:
    result = 1 / 0
except ZeroDivisionError:
    logger.exception("Ошибка при расчёте метрики релевантности")

logger.error("Ошибка загрузки PDF: timeout 2500 ms")
logger.warning("Circuit Breaker переключил поиск в FTS-fallback")
logger.info("Ответ RAG-контура сформирован за 2.4 с")
logger.debug("Обновлён кэш семантических запросов")

print("Log written to:", LOG_PATH)
