# -*- coding: utf-8 -*-
"""Запуск LR2: пять микросервисов и API Gateway."""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
SERVICES = [
    ("IAM", BASE / "iam_service.py", "8031"),
    ("Catalog", BASE / "catalog_service.py", "8032"),
    ("Q&A", BASE / "qa_service.py", "8033"),
    ("Applications", BASE / "applications_service.py", "8034"),
    ("Ingestion", BASE / "ingestion_service.py", "8035"),
]


def main() -> None:
    processes: list[subprocess.Popen] = []
    print("LR2 — микросервисы ResiliLib")
    for name, script, port in SERVICES:
        processes.append(subprocess.Popen([sys.executable, str(script)]))
        print(f"  {name:12} http://127.0.0.1:{port}/docs")
    processes.append(subprocess.Popen([sys.executable, str(BASE / "gateway.py")]))
    print("  Gateway      http://127.0.0.1:8030/")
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
