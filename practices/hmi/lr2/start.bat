@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set "PY=C:\Users\iufic\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if not exist "%PY%" set "PY=python"
cd /d "%~dp0"
if not exist logs mkdir logs

echo.
echo ============================================================
echo   LR2 HMI - TESTS
echo ============================================================
"%PY%" run_logged_tests.py
if errorlevel 1 goto tests_failed

echo.
echo ============================================================
echo   LOG ANALYSIS
echo ============================================================
"%PY%" analyze_logs.py --write --out-dir logs

echo.
echo ============================================================
echo   START PROTOTYPE
echo ============================================================
echo Logs: %~dp0logs
echo   test_run.log, events.jsonl, http.log
echo HTTP request logs will appear below.
"%PY%" run.py
pause
goto :eof

:tests_failed
echo.
echo TESTS FAILED - prototype was not started.
pause
exit /b 1
