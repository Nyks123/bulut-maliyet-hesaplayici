@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
    python uygulama.py
) else (
    py uygulama.py
)
pause
