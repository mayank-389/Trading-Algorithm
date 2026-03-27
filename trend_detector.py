"""
Trend Detector
Correlates technical analysis, news sentiment, and market data
"""

import logging
from datetime import datetime
from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TrendDetector:
    def __init__(self):
        github_token = os.getenv("GITHUB_TOKEN")
        if not github_token:
            raise ValueError("GITHUB_TOKEN not set in .env")
        self.client = ChatCompletionsClient(
            endpoint="https://models.inference.ai.azure.com",
            credential=AzureKeyCredential(github_token),
        )
        self.trending_stocks = []
    
    def correlate_signals(self, symbol, technical_data, news_sentiment, market_pulse):
        """Correlate signals using PROFESSIONAL TRADING RULES"""
        try:
            prompt = f"""Apply PROFESSIONAL INTRADAY TRADING RULES to this setup:

SYMBOL: {symbol}

TECHNICAL SIGNALS:
{technical_data}

NEWS SENTIMENT:
{news_sentiment}

MARKET CONTEXT:
{market_pulse}

PROFESSIONAL TRADER DECISION FRAMEWORK:

BUY SETUP (All must be YES):
□ Price breaking resistance? (YES/NO)
□ Volume spike >=1.5x? (YES/NO)
□ RSI 55-70? (YES/NO)
□ Price above VWAP/SMA50? (YES/NO)
□ Risk to SL ≤₹30? (YES/NO)
□ Target ≥₹100? (YES/NO)

SELL SETUP (All must be YES):
□ Price breaking support? (YES/NO)
□ Volume spike >=1.5x? (YES/NO)
□ RSI <45? (YES/NO)
□ Price below VWAP/SMA50? (YES/NO)
□ Risk to SL ≤₹30? (YES/NO)
□ Target ≥₹100? (YES/NO)

Provide:
1. VERDICT: STRONG TRADE / MODERATE SETUP / WEAK SETUP / NO TRADE
2. ACTION: BUY / SELL / NO TRADE
3. ENTRY: ₹[price]
4. STOP LOSS: ₹[price] (max risk ₹30)
5. TARGET: ₹[price] (min ₹100 profit)
6. RISK/REWARD: [calculation]
7. CONFIDENCE: [0-100%]
8. RULE COMPLIANCE: [which rules are met]
9. REASONING: [professional explanation]

Be strict. If any rule fails, say NO TRADE."""
            
            response = self.client.complete(
                model="gpt-4o",
                max_tokens=700,
                system="""You are a PROFESSIONAL intraday trader with strict discipline.
Rules are NON-NEGOTIABLE:
1. Breakout/breakdown setup must be confirmed
2. Volume spike REQUIRED (>=1.5x)
3. Risk MAXIMUM ₹30 per trade
4. Target MINIMUM ₹100 profit
5. One trade per day only
6. If any rule fails = NO TRADE

Think like a risk manager. Say NO TRADE if setup is weak.""",
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Correlation failed: {e}")
            return None
    
    def identify_sector_trends(self, sector_news, market_pulse):
        """Identify sector-wide trends"""
        try:
            prompt = f"""Based on news and market sentiment, what are the sector trends?

SECTOR NEWS:
{sector_news}

MARKET PULSE:
{market_pulse}

Identify:
1. HOT SECTORS (trending today)
2. COLD SECTORS (avoid)
3. ROTATION PATTERNS (money flowing where?)
4. VOLATILITY FORECAST
5. BEST TIME TO TRADE (morning/noon/afternoon)

Be concise."""
            
            response = self.client.complete(
                model="gpt-4o",
                max_tokens=600,
                system="You are a market analyst. Identify sector trends for intraday trading.",
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Sector analysis failed: {e}")
            return None
    
    def generate_trading_plan(self, morning_analysis):
        """Generate daily trading plan"""
        try:
            prompt = f"""Based on this morning analysis, generate a trading plan for today:

{morning_analysis}

Provide:
1. PRIMARY TRADING OPPORTUNITY
2. SECONDARY SETUP
3. STOP LOSS LEVELS ACROSS MARKET
4. PROFIT TARGETS
5. MARKET RISK FACTORS
6. IDEAL TRADING HOURS
7. PORTFOLIO ALLOCATION (% to each trade)

Today's date: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Market hours: 09:15 - 15:30 IST"""
            
            response = self.client.complete(
                model="gpt-4o",
                max_tokens=1000,
                system="""You are an intraday trading strategist.
Create a detailed, actionable trading plan for the day.
Focus on high-probability setups only.""",
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Plan generation failed: {e}")
            return None
    
    def monitor_live(self, active_positions):
        """Monitor positions in real-time"""
        try:
            positions_text = "\n".join([
                f"- {p['symbol']}: Entry {p['entry']}, TP {p['target']}, SL {p['stoploss']}"
                for p in active_positions
            ])
            
            prompt = f"""Monitor these active intraday positions:

{positions_text}

Provide:
1. POSITION STATUS (on track/at risk/exit)
2. PROFIT/LOSS PROJECTION
3. ACTION TO TAKE (Hold/Exit/Adjust)
4. RISK MANAGEMENT ALERTS

Be concise."""
            
            response = self.client.complete(
                model="gpt-4o",
                max_tokens=500,
                system="You are a trading risk manager. Monitor positions for exits.",
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Position monitoring failed: {e}")
            return None
    
    def end_of_day_review(self, trades_executed, pnl, key_events):
        """Generate end-of-day review"""
        try:
            prompt = f"""Review today's trading session:

TRADES EXECUTED: {len(trades_executed)}
Daily P&L: ₹{pnl}

Trades:
{chr(10).join([f'- {t}' for t in trades_executed])}

KEY MARKET EVENTS:
{key_events}

Provide:
1. SESSION ANALYSIS (what worked/what didn't)
2. MISTAKES MADE
3. LESSONS LEARNED
4. TOMORROW'S SETUP
5. RISK ADJUSTMENTS NEEDED"""
            
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=800,
                system="You are a trading coach. Review the day and prepare for tomorrow.",
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"Review failed: {e}")
            return None


# Test detector
if __name__ == "__main__":
    detector = TrendDetector()
    
    # Sample data
    tech_data = "RSI 65, MACD Bullish, Above SMA50"
    news_sentiment = "Positive news, analyst upgrades"
    market_pulse = "Strong uptrend, tech sector leading"
    
    print("\n" + "="*60)
    print("CORRELATING SIGNALS")
    print("="*60)
    correlation = detector.correlate_signals("INFY", tech_data, news_sentiment, market_pulse)
    print(correlation)
