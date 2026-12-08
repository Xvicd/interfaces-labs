# -*- coding: utf-8 -*-
"""Локальный запуск прототипа ЛР2 + сбор логов."""
from __future__ import annotations

import http.server
import json
import socketserver
import threading
import webbrowser
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
LOG_DIR = HERE / "logs"
LOG_DIR.mkdir(exist_ok=True)
EVENTS_LOG = LOG_DIR / "events.jsonl"
HTTP_LOG = LOG_DIR / "http.log"
PORT = 8040
_LOCK = threading.Lock()


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE), **kwargs)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path != "/api/events":
            self.send_error(404, "Not found")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 1024 * 1024:
                raise ValueError("invalid length")
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError("event must be an object")
        except (ValueError, json.JSONDecodeError) as exc:
            self.send_error(400, str(exc))
            return
        with _LOCK, EVENTS_LOG.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(payload, ensure_ascii=False) + "\n")
        self.send_response(204)
        self.end_headers()

    def log_message(self, fmt: str, *args) -> None:
        line = f"{datetime.now().isoformat(timespec='seconds')} {self.address_string()} {fmt % args}"
        with _LOCK, HTTP_LOG.open("a", encoding="utf-8") as stream:
            stream.write(line + "\n")
        print("[LR2]", line)


def open_browser() -> None:
    webbrowser.open(f"http://127.0.0.1:{PORT}/resilib_prototype.html")


def main() -> None:
    print(f"Логи: {LOG_DIR}")
    print(f"  events: {EVENTS_LOG}")
    print(f"  http:   {HTTP_LOG}")
    with socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Handler) as server:
        server.daemon_threads = True
        threading.Timer(0.7, open_browser).start()
        print(f"LR2 prototype: http://127.0.0.1:{PORT}/resilib_prototype.html")
        print("Ctrl+C — остановить сервер.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
