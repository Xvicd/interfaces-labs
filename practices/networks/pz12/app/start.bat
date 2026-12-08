@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set "PY=C:\Users\iufic\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if not exist "%PY%" set "PY=python"
cd /d "%~dp0"

where docker >nul 2>nul
if errorlevel 1 goto local

if not exist .env copy .env.example .env >nul
echo Starting Docker Compose...
docker compose up -d --build
if errorlevel 1 goto failed
echo.
echo API: http://localhost:8080/docs
docker compose ps
pause
goto :eof

:local
echo Docker not found. Starting local mode with in-memory repository.
set USE_IN_MEMORY=1
echo API: http://127.0.0.1:8080/docs
"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8080
pause
goto :eof

:failed
echo Docker Compose failed. Is Docker Desktop running?
pause
exit /b 1
