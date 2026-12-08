@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set "PY=C:\Users\iufic\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if not exist "%PY%" set "PY=python"
cd /d "%~dp0\app"
"%PY%" run_all.py
pause
