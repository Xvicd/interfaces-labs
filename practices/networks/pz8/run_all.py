# -*- coding: utf-8 -*-
"""Запуск PZ8: три сервиса + API Gateway."""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
SERVICES = [
    ("Catalog", BASE / "services" / "catalog_service.py", "8017"),
    ("Q&A", BASE / "services" / "qa_service.py", "8018"),
    ("Applications", BASE / "services" / "applications_service.py", "8019"),
]


def main() -> None:
    processes: list[subprocess.Popen] = []
    print("PZ8 — API Gateway + отдельные сервисы")
    for name, script, port in SERVICES:
        processes.append(subprocess.Popen([sys.executable, str(script)]))
        print(f"  {name:12} http://127.0.0.1:{port}/docs")
    processes.append(subprocess.Popen([sys.executable, str(BASE / "gateway.py")]))
    print("  Gateway      http://127.0.0.1:8020/")
    print("  Swagger      http://127.0.0.1:8020/docs")
    print("Ctrl+C — остановить всё.")
    try:
        while True:
            time.sleep(1)
            if any(process.poll() is not None for process in processes):
                break
    except KeyboardInterrupt:
        pass
    finally:
        for process in processes:
            process.terminate()
        for process in processes:
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == "__main__":
    main()
