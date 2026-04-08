# ⚡ Quick Start Guide - AI Trading System

## 3-Minute Setup

### Step 1: Install & Setup (2 min)

```bash
# Run this in the Trading folder
setup.bat
```

This will:

- ✅ Create Python virtual environment
- ✅ Install all dependencies
- ✅ Create .env file

### Step 2: Get Your API Keys (1 min)

#### Zerodha (FOR LIVE TRADING)

1. Go to [https://kite.trade/apps](https://kite.trade/apps)
2. Click "Create New" → Enter app name "AI-Trading"
3. Copy your **API Key**
4. Go to Settings → Generate tokens
5. Get **Access Token**

#### NewsAPI (For News)

1. Visit [https://newsapi.org](https://newsapi.org)
2. Sign up free
3. Copy **API Key**

#### Finnhub (For Stock Data)

1. Go to [https://finnhub.io](https://finnhub.io)
2. Sign up free
3. Copy **API Key**

#### Claude AI (You have from GitHub Student!)

1. Go to [https://console.anthropic.com](https://console.anthropic.com)
2. Get **API Key**

### Step 3: Configure

1. Open `.env` file
2. Paste your keys:

   ```ini
   ZERODHA_API_KEY=your_key
   NEWSAPI_KEY=your_key
   FINNHUB_API_KEY=your_key
   ANTHROPIC_API_KEY=your_key
   ```

3. Save file

### Step 4: Run Trading System

```bash
python main.py
```

## First Trade Example

```text
System boots up and shows:
📊 MORNING SCAN RESULTS...

🎯 TOP 5 STOCKS TO TRADE TODAY:
1. RELIANCE - RSI Oversold, +1.8% Target - CONFIDENCE: 9/10
2. INFY - Breakout above 50MA - CONFIDENCE: 8/10
3. TCS - Bullish crossover - CONFIDENCE: 7/10
...

You type: analyze RELIANCE

System shows:
✅ RELIANCE ANALYSIS
Price: ₹2430
📈 Patterns: Oversold, Above SMA50, Volume spike
📰 News: Positive analyst reports
🤖 AI Says: Strong buy, entry 2425-2435, target 2500, SL 2400

You type: trade RELIANCE BUY 1 2500

System:
✅ ORDER PLACED - Order ID: 12345
- Entry: ₹2430
- Target: ₹2500
- Stop Loss: ₹2400

📊 You're now in trade! System monitoring...
```

## Commands You'll Use

| Command | What It Does |
| --- | --- |
| `analyze RELIANCE` | Full AI analysis of stock |
| `screen` | Re-run stock screener |
| `monitor` | See your live positions |
| `zerodha` | Check connection to broker |
| `news INFY` | Get latest news on a stock |
| `eod` | End-of-day review |
| `help` | See all commands |

## Understanding the Output

### Stock Recommendation Example

```text
🎯 RELIANCE
Entry Zone: 2420-2430
Target: 2500
Stop Loss: 2380
Risk/Reward: 1:2 (EXCELLENT)
Confidence: 9/10
Reason: RSI oversold, volume surge, above SMA50
```

### Chart Pattern Alerts

```text
📈 BREAKOUT ABOVE RESISTANCE      ← BUY SIGNAL
✅ RSI OVERSOLD (<30)              ← BUY SIGNAL  
📈 MACD BULLISH CROSSOVER         ← BUY SIGNAL
💪 STRONG UPTREND                  ← TREND
```

### Trade Execution

```text
You: trade RELIANCE BUY 1 2500
System: 
  ✅ ORDER PLACED
  - Entry Price: ₹2430
  - Position Size: 1
  - Target: ₹2500 (+₹70)
  - Stop Loss: ₹2400 (-₹30)
```

## Money Management Rules

**The system auto-calculates:**

- Risk per trade: 2% of capital
- Position size: Based on stop loss
- Maximum positions: 5 concurrent

Example (₹100,000 capital):

- Risk per trade: ₹2,000
- If SL is ₹30 away → Buy 66 shares

## Real-Time Monitoring

Once in a trade:

```text
🟢 RELIANCE (LONG)
├─ Entry: ₹2430
├─ Current: ₹2450 (+₹20) ✅
├─ Target: ₹2500 (70% way there)
├─ Stop Loss: ₹2400 (50 points away)
└─ Status: ON TRACK

Press 'monitor' anytime to see all positions
```

## Pro Tips 🎯

1. **Start small** - Use 1 lot first, scale up after 5 wins
2. **Follow the plan** - Don't override AI signals with emotion
3. **News matters** - Check for earnings/announcements  
4. **Risk management** - NEVER skip stop loss
5. **End of day** - Always review trades for learning

## Troubleshooting

### Zerodha not connected

```text
Run: python zerodha_connector.py
Follow link to login
Copy request_token from URL
Add to .env file and restart
```

### No news showing up

- Check your NEWSAPI_KEY in .env
- Verify API quotas not exceeded

### AI not responding

- Check ANTHROPIC_API_KEY
- Verify internet connection

## Trading Statistics Example

After first day:

```text
📊 TODAY'S PERFORMANCE
├─ Trades: 3 executed
├─ Wins: 2 ✅
├─ Loss: 1 ❌
├─ Profit: ₹650
├─ Win Rate: 66%
└─ Review: Tech sector strong, repeat tomorrow
```

## IMPORTANT: Paper Trading First

**Before using real money:**

1. Test system for 1 week in paper trading
2. Verify all signals are accurate
3. Check your risk management works
4. Get comfortable with interface
5. Only THEN use real capital

**Run in paper mode by commenting out actual trades:**

```python
# In main.py, comment line:
# zerodha.place_order(...)  # This sends REAL orders

# Instead, log it:
# print(f"PAPER TRADE: {symbol} {action} {qty}")
```

## Next Steps

1. ✅ Run setup.bat
2. ✅ Add your API keys to .env
3. ✅ Run `python main.py`
4. ✅ Analyze your first stock
5. ✅ Place your first paper trade
6. ✅ Monitor and learn

---

**Questions?** Check README.md for detailed info.

**Ready?** → `python main.py`

🚀 Let's Trade!
