# -*- coding: utf-8 -*-
"""Запуск PZ7: три отдельных сервиса ResiliLib."""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
SERVICES = [
    ("Catalog", BASE / "catalog_service.py", "8007"),
    ("Q&A", BASE / "qa_service.py", "8008"),
    ("Applications", BASE / "applications_service.py", "8009"),
]


def main() -> None:
    processes: list[subprocess.Popen] = []
    print("PZ7 — отдельные сервисы ResiliLib")
    for name, script, port in SERVICES:
        processes.append(subprocess.Popen([sys.executable, str(script)]))
        print(f"  {name:12} http://127.0.0.1:{port}/docs")
    print("  Landing      http://127.0.0.1:8007/")
    print("Ctrl+C — остановить все сервисы.")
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
