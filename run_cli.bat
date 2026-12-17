@echo off
cd /d "%~dp0"
set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

echo Starting DSA Benchmarking Suite CLI...
echo.

"%PY%" CLIMainInterface.py

echo.
pause
