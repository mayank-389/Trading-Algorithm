@echo off
REM ============================================================
REM  AI TRADING DASHBOARD - Quick Launcher
REM  Double-click to start the professional trading system
REM ============================================================

echo.
echo ╔════════════════════════════════════════════════════════╗
echo ║    🚀 AI TRADING DASHBOARD                             ║
echo ║    Professional Zerodha Integration System             ║
echo ╚════════════════════════════════════════════════════════╝
echo.

REM Navigate to script directory
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist venv (
    echo ⚠️  Virtual environment not found
    echo Please run SETUP.bat first
    echo.
    pause
    exit /b 1
)

REM Check if .env exists
if not exist .env (
    echo ⚠️  .env file not found
    echo Creating default .env file...
    copy nul .env
    echo GITHUB_TOKEN=your_github_token >> .env
    echo NEWSAPI_KEY=your_newsapi_key >> .env
    echo FINNHUB_API_KEY=your_finnhub_key >> .env
    echo.
    echo ⚠️  Please update .env with your API keys!
    echo.
    pause
)

REM Activate and run
echo.
echo 🔄 Starting AI Trading Dashboard...
echo.

REM Use full Python executable path to avoid environment issues
venv\Scripts\python.exe trading_dashboard.py

if errorlevel 1 (
    echo.
    echo ❌ Error running dashboard
    echo Make sure all dependencies are installed:
    echo   pip install PyQt5 PyQtWebEngine pyqtgraph kiteconnect yfinance pandas ta requests python-dotenv azure-ai-inference
    echo.
    pause
)
