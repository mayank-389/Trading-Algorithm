@echo off
REM AI Trading System Setup Script for Windows

echo.
echo ═══════════════════════════════════════════════════════════════
echo   AI-POWERED INTRADAY TRADING SYSTEM WITH ZERODHA
echo ═══════════════════════════════════════════════════════════════
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.9+ from python.org
    pause
    exit /b 1
)

echo ✅ Python detected
python --version

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo.
    echo 📦 Creating virtual environment...
    python -m venv venv
    echo ✅ Virtual environment created
)

REM Activate virtual environment
echo.
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements
echo.
echo 📥 Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ═══════════════════════════════════════════════════════════════
echo   SETUP CONFIGURATION
echo ═══════════════════════════════════════════════════════════════
echo.

REM Check if .env file exists
if not exist ".env" (
    echo ⚠️  .env file not found!
    echo.
    echo Creating .env file from template...
    copy .env.example .env >nul
    echo ✅ Created .env
    echo.
    echo 📝 Next steps:
    echo   1. Edit .env file with your API keys:
    echo      - ZERODHA_API_KEY (from https://kite.trade/apps)
    echo      - NEWSAPI_KEY (from https://newsapi.org)
    echo      - FINNHUB_API_KEY (from https://finnhub.io)
    echo      - ANTHROPIC_API_KEY (from console.anthropic.com)
    echo.
    echo   2. For Zerodha, follow Zerodha authentication:
    echo      - Run: python zerodha_connector.py
    echo      - Login via URL, copy request_token
    echo      - Add to .env as ZERODHA_ACCESS_TOKEN
    pause
) else (
    echo ✅ .env file already exists
)

echo.
echo ═══════════════════════════════════════════════════════════════
echo   ✅ SETUP COMPLETE!
echo ═══════════════════════════════════════════════════════════════
echo.
echo 🚀 To start the trading system, run:
echo    python main.py
echo.
echo 📚 For more information, see README.md
echo.
pause
