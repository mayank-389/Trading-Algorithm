@echo off
REM Unified Trading System Launcher
REM 3 Modes: Train, Backtest, Live Trading

cd /d "%~dp0"

echo.
echo =====================================================================
echo   UNIFIED INTELLIGENT TRADING SYSTEM LAUNCHER
echo =====================================================================
echo.
echo   3 Complete Modes:
echo   1. TRAIN      - Learn from 2+ years of historical data
echo   2. BACKTEST   - Test strategy on 90 days of past data  
echo   3. TRADE      - Live trading with real-time market data
echo.
echo =====================================================================
echo.

REM Check if venv exists
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv venv
    echo Then: .\venv\Scripts\pip.exe install -r requirements.txt
    pause
    exit /b 1
)

REM Run unified system
.\venv\Scripts\python.exe unified_trading_system.py

pause
