# -*- coding: utf-8 -*-
"""Запуск unittest с сохранением вывода в logs/test_run.log."""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG_DIR = HERE / "logs"
LOG_DIR.mkdir(exist_ok=True)


def main() -> int:
    command = [sys.executable, "-m", "unittest", "-v", "test_prototype.py"]
    result = subprocess.run(command, cwd=HERE, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    output = (result.stdout or "") + (result.stderr or "")
    log_path = LOG_DIR / "test_run.log"
    stamp = datetime.now().isoformat(timespec="seconds")
    with log_path.open("a", encoding="utf-8") as stream:
        stream.write(f"\n===== TEST RUN {stamp} =====\n")
        stream.write(output)
        stream.write(f"EXIT CODE: {result.returncode}\n")
    print(output, end="")
    print(f"\nЛог тестов: {log_path}")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
