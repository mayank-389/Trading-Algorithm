# 🚀 AI-Powered Intraday Trading System with Zerodha Integration

An intelligent intraday trading platform that uses AI (Claude), real-time news analysis, and technical indicators to identify and execute high-probability trades on the Indian stock market.

## 📋 Features

✅ **AI Stock Screener** - Uses Claude to identify intraday opportunities  
✅ **Real-time News Monitoring** - Tracks market sentiment and stock-specific news  
✅ **Live Chart Analysis** - Technical indicators, pattern recognition, support/resistance  
✅ **Trend Correlation** - Combines technicals + news + market sentiment  
✅ **Zerodha Integration** - Live trading with KiteConnect API  
✅ **Multi-timeframe Analysis** - 5min, 15min, 30min, 1hour charts  

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│     AI TRADING ORCHESTRATOR (main.py)   │
└─────────────────────────────────────────┘
  │
  ├─ Stock Screener (stock_screener.py)
  │  └─ AI analyzes technical data
  │  └─ Filters NSE Nifty 50 stocks
  │  └─ Ranks by probability
  │
  ├─ News Monitor (news_monitor.py)
  │  └─ NewsAPI integration
  │  └─ Finnhub API
  │  └─ Sentiment analysis with AI
  │
  ├─ Chart Analyzer (chart_analyzer.py)
  │  └─ RSI, MACD, Bollinger Bands
  │  └─ Support/Resistance detection
  │  └─ Pattern recognition
  │
  ├─ Trend Detector (trend_detector.py)
  │  └─ Correlates all signals
  │  └─ Generates trading plans
  │  └─ Position monitoring
  │
  └─ Zerodha Connector (zerodha_connector.py)
     └─ KiteConnect API
     └─ Live order execution
     └─ Position management
```

## 🔧 Setup & Installation

### 1. **Install Python & Dependencies**

```bash
# Navigate to project folder
cd d:\Application\Trading

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 2. **Get API Keys**

#### 🔑 Zerodha (Stock Trading)
1. Go to https://kite.trade/apps
2. Create an app & get API key
3. Use KiteConnect to get access token

#### 📰 NewsAPI (Market News)
1. Sign up: https://newsapi.org
2. Get free API key

#### 📊 Finnhub (Stock Data)
1. Sign up: https://finnhub.io
2. Get free API key

#### 🤖 Claude AI (from GitHub Student)
1. You have access through GitHub Student offer
2. Get API key from https://console.anthropic.com

### 3. **Configure Environment**

```bash
# Copy example file
copy .env.example .env

# Edit .env with your keys
# Replace all "your_*_here" values
```

### 4. **Get Zerodha Access Token**

```python
from zerodha_connector import zerodha

# Step 1: Get login URL
login_url = zerodha.get_login_url()
print(login_url)
# Open in browser, login

# Step 2: Get request token from redirect URL
# It will be in URL as "request_token=xxxxx"

# Step 3: Generate session
access_token = zerodha.generate_session("your_request_token")
# Add this to .env as ZERODHA_ACCESS_TOKEN
```

## 🎯 How to Use

### Quick Start

```bash
python main.py
```

This launches the trading system. You get:

1. **Morning Scan** - Full market analysis at open
2. **Stock Recommendations** - Top 5 picks with AI analysis
3. **News & Sentiment** - Market pulse + sector trends
4. **Trading Plan** - Daily strategy with entry/exit levels

### Available Commands

```
analyze RELIANCE        - Full technical + news + AI analysis
zerodha                 - Check Zerodha connection status
screen                  - Re-run stock screener
news INFY               - Get live news for stock
monitor                 - Monitor active positions
trade RELIANCE BUY 1 2800  - Place order on Zerodha
eod                     - End of day review
help                    - Show all commands
exit                    - Close system
```

## 📊 How It Works

### Morning Workflow

```
09:00 AM → Market Pre-open
├─ Fetch yesterday's data
├─ AI screens best stocks
├─ Check overnight news
├─ Analyze sector trends
└─ Generate trading plan

09:15 AM → Market Open
├─ Monitor price action
├─ News monitoring starts
├─ Execute setups
└─ Set alerts

3:30 PM → Market Close
├─ Close positions
├─ Calculate P&L
└─ Review trades
```

### AI Analysis Process

**Stock Screener:**
1. Fetches 1-hour technical data for Nifty 50
2. Calculates RSI, SMA, volatility
3. Claude AI ranks by intraday probability
4. Returns top 5 with entry/exit levels

**News Monitor:**
1. Real-time news from NewsAPI + Finnhub
2. AI analyzes sentiment (Bullish/Bearish)
3. Identifies catalysts
4. Sector trend correlation

**Chart Analyzer:**
- Detects support/resistance
- Identifies breakouts
- MACD, RSI, Bollinger Band signals
- Interactive chart generation

**Trend Detector:**
- Correlates tech + news + sentiment
- Generates confidence scores
- Creates daily trading plan
- Risk management alerts

### Trade Execution on Zerodha

```python
# AI identifies setup
├─ Calls zerodha.place_order()
├─ Sends MARKET order
├─ Entry price: Current price
└─ Position added to active tracker

# During trade
├─ Monitors live price
├─ Alerts at levels
├─ Suggests exits
└─ Tracks P&L

# Exit
├─ Manual close or
├─ Automated at target
├─ Records trade details
└─ Calculates performance
```

## 📈 Key Modules Explained

### stock_screener.py
- **Input**: Nifty 50 OHLC data
- **Processing**: RSI, volatility, trend analysis
- **Output**: Top picks with scores
- **AI**: Claude rates setup quality

### news_monitor.py
- **Input**: NewsAPI, Finnhub APIs
- **Processing**: Sentiment analysis
- **Output**: Bullish/Bearish scores
- **Usage**: Sector trends + stock-specific

### chart_analyzer.py
- **Input**: 15-min candlestick data
- **Processing**: 20+ indicators
- **Output**: Patterns + support/resistance
- **Charts**: Interactive HTML export

### zerodha_connector.py
- **connect()** - Authenticate with API
- **place_order()** - Send market/limit orders
- **get_positions()** - Current open trades
- **cancel_order()** - Exit positions

## ⚙️ Configuration (config.py)

Adjust these for your trading style:

```python
# Time frame
INTRADAY_TIME_FRAME = "15min"  # Change to 5min, 30min, 60min

# Risk management
RISK_PERCENTAGE = 2  # % of capital per trade
CAPITAL = 100000  # Trading capital in ₹

# Technical levels
RSI_OVERBOUGHT = 70
RSI_OVERSOLD = 30

# Stock selection
MAX_STOCKS_TO_TRACK = 10
```

## 🎓 Example Trading Scenario

```
Morning (09:15 AM):
- AI screener identifies INFY as #1 pick
- News: Strong Q4 guidance from analysts
- Chart: RSI 35 (oversold), above SMA50
- Signal: Confidence 9/10, STRONG BUY

System Action:
- Recommends: Buy INFY at 1850-1855
- Target: 1885 (+1.8%)
- Stop Loss: 1820
- Risk/Reward: 1:2 (excellent)

Trader Action:
- Manual approval to trade
- System places order at market
- Monitors position live

Real-time Monitoring:
- Price hits 1875 → Alert: "50% target"
- Price hits 1885 → Alert: "Target reached"
- Trader closes at 1885 → Profit ₹350 (1 lot = 1 share)

End of Day:
- Review: 2 wins, 0 losses, ₹850 profit
- Analysis: Tech sector strong, trend continues tomorrow
```

## 🚨 Risk Management

The system includes:
- ✅ Stop loss at 2% below entry
- ✅ Risk per trade: 2% of capital
- ✅ Maximum 5 concurrent positions
- ✅ Alerts before entering overbought zones
- ✅ Auto-close at profit targets

## 📱 Live Monitoring

```
🔴 ACTIVE POSITIONS (3)
├─ RELIANCE: Entry 2450 | Target 2500 | SL 2400 | P&L: +₹520
├─ INFY: Entry 1850 | Target 1885 | SL 1820 | P&L: +₹350
└─ TCS: Entry 3200 | Target 3280 | SL 3150 | P&L: -₹150 (ALERT!)

📊 TODAY'S P&L: +₹720
```

## 🔧 Troubleshooting

### "Zerodha not connected"
```bash
# Need to generate access token
python -c "from zerodha_connector import zerodha; print(zerodha.get_login_url())"
# Login, copy request_token from redirect URL
```

### "No news available"
- Check NEWSAPI_KEY and FINNHUB_API_KEY
- Verify API quotas not exceeded

### "Indicators not calculating"
- Ensure yfinance downloads latest data
- Check internet connection

### "AI not responding"
- Verify ANTHROPIC_API_KEY
- Check Claude API quota

## 📚 Learning Resources

- **Zerodha KiteConnect**: https://kite.trade/docs
- **Technical Analysis**: https://school.stockcharts.com
- **Claude API**: https://docs.anthropic.com

## ⚡ Performance Tips

1. **Cache data** - Don't re-download every cycle
2. **Batch news requests** - Combine multiple stocks
3. **Use 15-min charts** - Best for intraday volatility
4. **AI refinement** - Ask follow-up questions to narrow setup
5. **Market hours trading** - Avoid pre-market/after-hours

## 💡 Pro Tips

1. **Pre-market analysis** (9:00-9:15)
   - Screen stocks
   - Check overnight news
   - Set up alerts

2. **Trade active hours** (9:30-3:00)
   - Follow momentum
   - Take quick profits
   - Avoid chasing

3. **Position management**
   - Scale into moves
   - Trail stops behind support
   - Let winners run to targets

## 📞 Support

For issues or questions:
1. Check error logs in console
2. Verify API keys in .env
3. Test individual modules first
4. Check internet connection

## ⚠️ Disclaimer

This is an **educational trading tool**. Always:
- ✅ Start with paper trading (no real money)
- ✅ Use proper risk management
- ✅ Never risk more than 2% per trade
- ✅ Have a trading plan for each day
- ✅ Keep emotions out of trading
- ✅ This is NOT financial advice

**Trading involves risk of loss. Past performance ≠ Future results.**

---

**Ready to trade? Run: `python main.py`**

🚀 Happy Trading! 📈
Start Investing From Today
