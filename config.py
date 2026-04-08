"""
Configuration file for AI Trading System
Store all API keys and settings here
"""

import os
from dotenv import load_dotenv

load_dotenv()


def _as_bool(raw: str) -> bool:
    return str(raw).strip().lower() in {"1", "true", "yes", "on"}

# ============ ZERODHA (KiteConnect) ============
ZERODHA_API_KEY = os.getenv("ZERODHA_API_KEY", "your_api_key")
ZERODHA_ACCESS_TOKEN = os.getenv("ZERODHA_ACCESS_TOKEN", "")
ZERODHA_USERID = os.getenv("ZERODHA_USERID", "")
ZERODHA_PASSWORD = os.getenv("ZERODHA_PASSWORD", "")

# ============ UPSTOX ============
UPSTOX_API_KEY = os.getenv("UPSTOX_API_KEY", "")
UPSTOX_API_SECRET = os.getenv("UPSTOX_API_SECRET", "")
UPSTOX_REDIRECT_URI = os.getenv("UPSTOX_REDIRECT_URI", "")
UPSTOX_ACCESS_TOKEN = os.getenv("UPSTOX_ACCESS_TOKEN", "")
# Optional JSON map, example:
# {"RELIANCE":"NSE_EQ|INE002A01018","TCS":"NSE_EQ|INE467B01029"}
UPSTOX_SYMBOL_MAP_JSON = os.getenv("UPSTOX_SYMBOL_MAP_JSON", "{}")

# ============ BROKER COMBO ROUTING ============
PREFERRED_QUOTE_BROKER = os.getenv("PREFERRED_QUOTE_BROKER", "upstox").lower()
PREFERRED_ORDER_BROKER = os.getenv("PREFERRED_ORDER_BROKER", "zerodha").lower()

# ============ NEWS & SENTIMENT ============
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "your_newsapi_key")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "your_finnhub_key")

# ============ AI (GitHub Student Pack - FREE ChatGPT) ============
# Get from https://github.com/settings/tokens
# FREE: GPT-4o, Claude-3.5-Sonnet, Llama-2, etc via GitHub Student Pack
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "your_github_token")

# ============ EXECUTION MODE ============
# true  -> simulate orders in app (paper trading)
# false -> send real orders to broker APIs
PAPER_MODE = _as_bool(os.getenv("PAPER_MODE", "true"))

# ============ PROFESSIONAL TRADING PARAMETERS ============

# Capital & Risk Management
TRADING_CAPITAL = float(os.getenv("TRADING_CAPITAL", "1300"))  # ₹1300 per trade
MAX_LOSS_PER_TRADE = 30  # ₹30-40 maximum loss
MIN_TARGET_PROFIT = 100  # ₹100+ minimum target
RISK_REWARD_RATIO = 1/3  # Minimum 1:3 (₹30 risk for ₹100 profit)

# Trade Management
MAX_TRADES_PER_DAY = 1  # Only ONE trade per day
POSITION_SIZING = "dynamic"  # Based on SL × Risk %
MAX_CONCURRENT_POSITIONS = 1  # Only 1 open position

# Technical Indicators (Professional Rules)
INTRADAY_TIME_FRAME = "15min"  # 15-min candles for breakout detection

# Setup Rules
RSI_BUY_ZONE = (55, 70)  # Buy when RSI in this range
RSI_SELL_ZONE = (0, 45)  # Sell when RSI in this range
VOLUME_SPIKE_MULTIPLIER = 1.5  # Volume must be >= 1.5x average
PRICE_BREAK_CONFIRMATION = True  # Require price break of resistance/support

# Support/Resistance & Moving Averages
LOOKBACK_PERIODS = 20  # For S/R calculation
SMA_SHORT = 9
SMA_MID = 20
SMA_LONG = 50

# Breakout Detection
BREAKOUT_ENABLED = True
BREAKDOWN_ENABLED = True

# Entry Rules
ENTRY_AT_BREAKOUT = "confirmed"  # "immediate" or "confirmed"
ENTRY_GAP_TOLERANCE = 0.5  # % gap allowed from breakout level

# Exit Rules
TARGET_MULTIPLIER = 3.33  # ₹30 risk × 3.33 = ₹100 target
STOP_LOSS_TYPE = "fixed"  # "fixed" or "trailing"
STOP_LOSS_VALUE = 30  # ₹30 fixed SL

# News Monitoring
NEWS_UPDATE_INTERVAL = 300  # 5 minutes in seconds
NEWS_IMPACT_THRESHOLD = 0.7  # 0-1 scale for material news

# Trading Hours
MARKET_OPEN = "09:15"
MARKET_CLOSE = "15:30"
PRE_MARKET_OPEN = "09:00"
PRE_MARKET_CLOSE = "09:15"

# ============ DISCIPLINE SETTINGS ============
SKIP_WEAK_SETUPS = True  # Don't trade weak setups
MIN_CONFIDENCE_LEVEL = 75  # Minimum 75% confidence to trade
FOLLOW_RULES_STRICTLY = True  # No exceptions to risk rules
SINGLE_BEST_TRADE_ONLY = True  # Only suggest 1 best trade, not multiple

print("✅ Professional Trading Configuration Loaded")
print(f"   Capital: ₹{TRADING_CAPITAL}")
print(f"   Max Loss: ₹{MAX_LOSS_PER_TRADE}")
print(f"   Target: ₹{MIN_TARGET_PROFIT}+")
print(f"   Max Trades/Day: {MAX_TRADES_PER_DAY}")

