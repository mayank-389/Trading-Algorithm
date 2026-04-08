@echo off
REM INTELLIGENT AUTONOMOUS TRADING PLATFORM
REM Full auto-trading with stock screening, signal generation, and auto-execution

setlocal enabledelayedexpansion

cd /d "%~dp0"

echo.
echo ============================================================
echo INTELLIGENT AUTONOMOUS TRADING PLATFORM
echo ============================================================
echo.
echo Features:
echo   • Auto stock screening (finds best Indian stocks)
echo   • Real-time entry/exit signals
echo   • Automatic trade execution
echo   • Position monitoring with auto-exit
echo   • Live performance tracking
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

echo Starting intelligent autonomous trading platform...
echo.

REM Run intelligent auto trader
"venv\Scripts\python.exe" intelligent_auto_trader.py

pause
