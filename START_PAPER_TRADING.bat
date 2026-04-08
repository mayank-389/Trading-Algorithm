@echo off
REM PAPER TRADING QUICK START
REM Launch paper trading platform with a single click

setlocal enabledelayedexpansion

cd /d "%~dp0"

echo.
echo ============================================================
echo PAPER TRADING PLATFORM - QUICK START
echo ============================================================
echo.

REM Check if venv exists
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Run setup.bat first to create it.
    pause
    exit /b 1
)

REM Set paper mode
set PAPER_MODE=true

echo Starting paper trading platform...
echo.

REM Run paper trading runner
"venv\Scripts\python.exe" paper_trading_runner.py

pause
