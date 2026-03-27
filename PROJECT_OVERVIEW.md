# Project File Structure & Overview

## 📁 Directory Layout

```
d:\Application\Trading/
├── main.py                      # 🚀 Main entry point - orchestrates everything
├── config.py                    # ⚙️ Configuration & settings
├── requirements.txt             # 📦 Python dependencies
├── setup.bat                    # 🔧 One-click setup script
├── test_components.py           # 🧪 Test individual modules
│
├── MODULES (Core functionality):
├── zerodha_connector.py         # 🔗 Broker integration (KiteConnect)
├── stock_screener.py            # 🔍 AI stock selection
├── news_monitor.py              # 📰 News & sentiment analysis
├── chart_analyzer.py            # 📊 Technical analysis & indicators
├── trend_detector.py            # 📈 Signal correlation & planning
│
├── DATA & CONFIG:
├── .env                         # 🔑 API keys (GITIGNORE - don't commit!)
├── .env.example                 # 📋 Template for .env
│
└── DOCUMENTATION:
    ├── README.md                # 📚 Full documentation
    ├── QUICK_START.md           # ⚡ 3-minute quick start
    └── PROJECT_OVERVIEW.md      # 📄 This file


## 📄 File Descriptions

### Core Application Files

#### main.py (🚀 Entry Point)
**Purpose**: Orchestrates entire trading system
**Key Classes**: TradingSystem
**Key Methods**:
- `morning_scan()` - Full market analysis at open
- `analyze_stock(symbol)` - Deep dive on one stock
- `place_trade(symbol, action, qty, target)` - Execute trades
- `live_monitoring()` - Watch active positions
- `end_of_day()` - Daily review
- `run_continuous()` - Main loop

**Usage**: `python main.py`

#### config.py (⚙️ Configuration)
**Purpose**: Centralized settings & API keys
**Key Variables**:
- `ZERODHA_API_KEY` - Broker API
- `ANTHROPIC_API_KEY` - AI service
- `NEWSAPI_KEY` - News data
- `INTRADAY_TIME_FRAME` - Chart timeframe
- `RISK_PERCENTAGE` - Risk per trade
- `CAPITAL` - Trading capital

**Usage**: `from config import *` (auto-loaded)

#### zerodha_connector.py (🔗 Broker Integration)
**Purpose**: Connect to Zerodha broker & execute trades
**Key Classes**: ZerodhaConnector
**Key Methods**:
- `connect()` - Authenticate with broker
- `place_order(symbol, qty, price, side)` - Send order
- `place_bracket_order()` - SL + Target order
- `get_positions()` - Current open trades
- `get_quote(symbol)` - Real-time price
- `cancel_order(order_id)` - Exit position

**Technology**: KiteConnect API

#### stock_screener.py (🔍 AI Stock Selection)
**Purpose**: AI picks best intraday trading opportunities
**Key Classes**: AIStockScreener
**Key Methods**:
- `fetch_technicals(symbol)` - Get OHLC & indicators
- `get_market_data()` - Screen top 10 stocks
- `screen_stocks_with_ai()` - Claude ranks stocks
- `refine_analysis(question)` - Ask follow-up questions
- `run_full_screen()` - Complete screening

**AI Model**: Claude 3.5 Sonnet
**Data**: yfinance (NSE stocks)

#### news_monitor.py (📰 News & Sentiment)
**Purpose**: Monitor real-time news and extract market sentiment
**Key Classes**: NewsMonitor
**Key Methods**:
- `get_stock_news(query)` - Fetch from NewsAPI
- `get_finnhub_news(symbol)` - Alternative source
- `analyze_sentiment_with_ai()` - AI sentiment analysis
- `monitor_sector_trends()` - Track sectors
- `get_market_pulse()` - Overall market sentiment
- `watch_stock(symbol)` - Monitor one stock

**APIs**: NewsAPI, Finnhub
**AI Analysis**: Claude

#### chart_analyzer.py (📊 Technical Analysis)
**Purpose**: Analyze candlestick charts and detect patterns
**Key Classes**: ChartAnalyzer
**Key Methods**:
- `fetch_ohlc(symbol)` - Download price data
- `calculate_indicators(df)` - RSI, MACD, Bollinger Bands, ATR, etc.
- `detect_patterns(df)` - Breakouts, crossovers, support/resistance
- `analyze_with_ai(symbol, df)` - AI chart interpretation
- `create_chart(symbol, df)` - Interactive chart HTML
- `full_analysis(symbol)` - Complete chart analysis

**Indicators** (20+):
- Momentum: RSI, Stochastic, MACD
- Trend: SMA, EMA
- Volatility: Bollinger Bands, ATR
- Volume: Volume ratio

**Charts**: Interactive plotly visualization

#### trend_detector.py (📈 Signal Correlation)
**Purpose**: Correlate technical, fundamental, and sentiment signals
**Key Classes**: TrendDetector
**Key Methods**:
- `correlate_signals()` - Combine all signals
- `identify_sector_trends()` - Sector analysis
- `generate_trading_plan()` - Daily strategy
- `monitor_live()` - Position monitoring
- `end_of_day_review()` - Session analysis

**Output**: Confidence scores, entry/exit levels, risk ratings

### Configuration Files

#### .env (🔑 API Keys)
**Purpose**: Store sensitive credentials
**Never commit this file!** (.gitignore protected)
**Content**:
```
ZERODHA_API_KEY=xxxxx
ZERODHA_ACCESS_TOKEN=xxxxx
NEWSAPI_KEY=xxxxx
FINNHUB_API_KEY=xxxxx
ANTHROPIC_API_KEY=xxxxx
TRADING_CAPITAL=100000
```

#### .env.example (📋 Template)
**Purpose**: Template for users
**Usage**: Copy to .env and fill in your keys

#### requirements.txt (📦 Dependencies)
**Purpose**: All Python packages needed
**Key Packages**:
- `kiteconnect` - Zerodha broker API
- `yfinance` - Stock data
- `anthropic` - Claude AI
- `requests`, `pandas` - Data processing
- `plotly` - Charting
- `ta` - Technical analysis indicators

#### setup.bat (🔧 Setup Script - Windows)
**Purpose**: One-click setup for Windows
**Does**:
1. Checks Python is installed
2. Creates virtual environment
3. Installs dependencies
4. Creates .env template

**Usage**: Double-click setup.bat

#### test_components.py (🧪 Testing Module)
**Purpose**: Test individual components before running live
**Tests**:
1. Import test - verify all modules load
2. Zerodha connection
3. Stock screener
4. News monitor
5. Chart analyzer
6. AI connectivity
7. Full demo on RELIANCE

**Usage**: `python test_components.py`

### Documentation Files

#### README.md (📚 Full Documentation)
**Contents**:
- Feature overview
- Architecture diagram
- Installation guide
- API setup steps
- How it works section
- Module explanations
- Configuration reference
- Risk management
- Troubleshooting

#### QUICK_START.md (⚡ Quick Start)
**Contents**:
- 3-minute setup
- API key collection
- First trade example
- Command reference
- Output explanation
- Pro tips
- Paper trading warning

#### PROJECT_OVERVIEW.md (📄 This File)
**Contents**:
- File structure
- File descriptions
- Technology stack
- Data flow diagrams
- Module responsibilities


## 🔄 Data Flow

```
1. USER STARTS SYSTEM
   │
   └──→ main.py runs
       │
       ├──→ config.py (loads settings)
       │
       └──→ zerodha_connector.py (connects to broker)


2. MORNING SCAN (09:15 AM)
   │
   ├──→ news_monitor.py
   │    └─→ NewsAPI / Finnhub APIs
   │    └─→ Claude AI analyzes sentiment
   │
   ├──→ stock_screener.py
   │    └─→ yfinance downloads Nifty50 data
   │    └─→ Calculates indicators (RSI, SMA, volatility)
   │    └─→ Claude AI ranks by probability
   │
   └──→ trend_detector.py
        └─→ Correlates signals
        └─→ Generates daily trading plan


3. INTRADAY MONITORING (9:15 - 3:30)
   │
   ├──→ chart_analyzer.py (live price updates)
   │    └─→ yfinance 15min candles
   │    └─→ Calculate real-time indicators
   │    └─→ Detect breakouts
   │
   ├──→ news_monitor.py (continuous news feed)
   │    └─→ Monitor for catalysts
   │    └─→ Alert on important news
   │
   ├──→ trend_detector.py (position monitoring)
   │    └─→ Check P&L
   │    └─→ Alert near targets/SL
   │
   └──→ zerodha_connector.py
        └─→ Execute trades when signal confirmed
        └─→ Manage positions
        └─→ Track P&L


4. END OF DAY (3:30 PM)
   │
   └──→ trend_detector.py
        └─→ Close all positions
        └─→ Calculate daily P&L
        └─→ Review trades
        └─→ Generate insights for tomorrow
```

## 🛠️ Technology Stack

**Language**: Python 3.9+

**Core Libraries**:
- `kiteconnect` - Zerodha broker
- `yfinance` - Stock data
- `anthropic` - Claude AI
- `pandas` - Data analysis
- `plotly` - Interactive charts
- `ta` - 20+ technical indicators

**APIs**:
- Zerodha KiteConnect (Trading)
- yfinance (Stock data)
- NewsAPI (General news)
- Finnhub (Stock-specific news)
- Anthropic Claude (AI analysis)

**Database**: None (real-time analysis, no persistence)

## 📊 Key Metrics & Outputs

**AI Confidence Score** (1-10)
- How likely the trade will profit
- Based on technical + news + sentiment alignment

**Risk/Reward Ratio**
- Target profit vs stop loss
- Example: 1:2 (₹100 target, ₹50 stop loss)

**Technical Indicators**:
- RSI: Overbought (>70), Oversold (<30)
- MACD: Bullish/Bearish crossovers
- Bollinger Bands: Pricing extremes
- Support/Resistance: Key levels

**Sentiment Levels**:
- Bullish: Strong buy signals
- Neutral: Mixed signals
- Bearish: Sell signals

**Pattern Recognition**:
- Breakouts above resistance
- Breakdowns below support
- Moving average alignment
- Volume confirmation

## 🔐 Security Notes

**Never commit**:
- `.env` file (contains API keys!)
- `__pycache__/` (binary files)
- `.venv/` or `venv/` (virtual env)

**Protect your .env**:
```
# Add to .gitignore:
.env
.env.local
*.log
venv/
__pycache__/
```

**API Key Safety**:
- Limited permissions per API
- Rotate keys monthly
- Use environment variables
- Never hardcode keys in code

## 🚀 Execution Flow

1. User runs `python main.py`
2. System loads config from `.env`
3. Connects to Zerodha broker
4. Runs morning scan (stocks + news)
5. AI generates trading recommendations
6. User selects stock to analyze
7. Deep dive analysis (chart + news)
8. User confirms trade
9. System executes order on Zerodha
10. Live monitoring of positions
11. User exits at target or stops
12. End-of-day review
13. Repeat next day

## 📈 Trading Workflow Example

```
9:00 AM  → System boots, fetches overnight data
9:15 AM  → Market opens, morning scan complete
         → Top 5 stocks recommended with scores
         → Daily plan: 3 setups identified

9:30 AM  → First setup ready: RELIANCE RSI 28
         → AI confidence 9/10
         → User types: "trade RELIANCE BUY 1 2500"
         → System places order at market
         → Entry: ₹2430, Target: ₹2500, SL: ₹2400

10:45 AM → News: Positive earnings surprises
         → Sentiment strengthens
         → Price hits ₹2465 (+₹35)
         → Alert: "50% to target"

11:20 AM → Price hits ₹2500 target
         → Alert: "Target reached!"
         → User closes manually
         → Profit: ₹70/share = ₹70 realized

12:00 PM → Setup #2: TCS bullish breakout
         → Trade again...

3:30 PM  → Market closes
         → End-of-day review
         → 3 trades: 2 wins, 1 loss
         → Daily profit: ₹850
         → System logs all data for tomorrow
```

## 🎯 Module Dependencies

```
main.py
├─ config.py
├─ zerodha_connector.py
⁣├─ stock_screener.py
│  ├─ config.py
│  ├─ yfinance
│  └─ anthropic (Claude AI)
├─ news_monitor.py
│  ├─ config.py
│  ├─ requests (APIs)
│  └─ anthropic
├─ chart_analyzer.py
│  ├─ yfinance
│  ├─ pandas / numpy
│  ├─ ta (indicators)
│  ├─ plotly
│  └─ anthropic
└─ trend_detector.py
   └─ anthropic
```

---

**Now you understand the full structure! Ready to trade?** → `python main.py`

🚀 Happy Trading! 📈
