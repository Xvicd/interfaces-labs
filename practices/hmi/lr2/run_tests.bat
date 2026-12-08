@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set "PY=C:\Users\iufic\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if not exist "%PY%" set "PY=python"
cd /d "%~dp0"
if not exist logs mkdir logs
"%PY%" run_logged_tests.py
"%PY%" analyze_logs.py --write --out-dir logs
pause
