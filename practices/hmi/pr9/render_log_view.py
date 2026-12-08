# -*- coding: utf-8 -*-
"""Рендер файла thecode.log в HTML для скриншота в отчёте."""
import html
import os

BASE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(BASE, "thecode.log")
OUT = os.path.join(BASE, "python_log_view.html")

with open(LOG, encoding="utf-8") as f:
    lines = f.read().splitlines()

rows = []
for i, line in enumerate(lines, 1):
    line = line.replace(BASE + os.sep, "...\\")
    cls = ""
    if " ERROR " in line or line.startswith("Traceback") or "ZeroDivisionError" in line:
        cls = "err"
    elif " WARNING " in line:
        cls = "warn"
    elif " INFO " in line:
        cls = "info"
    elif " DEBUG " in line:
        cls = "debug"
    rows.append(
        f'<div class="row {cls}"><span class="ln">{i:02d}</span>'
        f'<span class="txt">{html.escape(line) or "&nbsp;"}</span></div>'
    )

html_doc = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>thecode.log — просмотр файла</title>
<style>
  *{{box-sizing:border-box}}
  body{{margin:0;background:#0f172a;color:#e5e7eb;font:14px/1.5 'Segoe UI',Arial,sans-serif}}
  .wrap{{max-width:1180px;margin:0 auto;padding:26px}}
  h1{{font-size:22px;margin:0 0 6px;color:#f8fafc}}
  .sub{{color:#94a3b8;margin-bottom:18px}}
  .editor{{background:#0b1220;border:1px solid #1e293b;border-radius:10px;overflow:hidden;box-shadow:0 16px 42px rgba(0,0,0,.4)}}
  .head{{display:flex;align-items:center;justify-content:space-between;padding:10px 14px;background:#111827;border-bottom:1px solid #1e293b;color:#94a3b8;font-size:12px}}
  .head b{{color:#93c5fd}}
  .body{{padding:12px 0;font-family:Consolas,'Courier New',monospace;font-size:12.2px;line-height:1.55;overflow:auto;max-height:560px}}
  .row{{display:flex;white-space:pre}}
  .ln{{width:52px;flex:0 0 52px;text-align:right;padding-right:14px;color:#475569;user-select:none;border-right:1px solid #172033;margin-right:14px}}
  .txt{{padding-right:18px}}
  .debug .txt{{color:#93c5fd}}
  .info .txt{{color:#86efac}}
  .warn .txt{{color:#fbbf24}}
  .err .txt{{color:#f87171}}
  .foot{{padding:8px 14px;background:#111827;border-top:1px solid #1e293b;color:#64748b;font-size:11.5px}}
</style>
</head>
<body>
<div class="wrap">
  <h1>Файл thecode.log после выполнения Python-скрипта</h1>
  <div class="sub">Модуль logging: вывод одновременно в консоль и в файл, уровни DEBUG / INFO / WARNING / ERROR.</div>
  <div class="editor">
    <div class="head"><b>thecode.log</b><span>UTF-8 · {len(lines)} строк</span></div>
    <div class="body">
      {''.join(rows)}
    </div>
    <div class="foot">Путь: workspace/methodichki/assets/ПЧМИ/pz9/thecode.log</div>
  </div>
</div>
</body>
</html>
"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(html_doc)
print("Saved:", OUT)
