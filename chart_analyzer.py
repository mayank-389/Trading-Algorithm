"""
Chart Analyzer
Technical analysis and chart pattern recognition
"""

import yfinance as yf
import pandas as pd
import logging
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.trend import MACD, EMAIndicator, SMAIndicator
from ta.volatility import BollingerBands, AverageTrueRange
import plotly.graph_objects as go
from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChartAnalyzer:
    def __init__(self):
        github_token = os.getenv("GITHUB_TOKEN")
        if not github_token:
            raise ValueError("GITHUB_TOKEN not set in .env")
        self.client = ChatCompletionsClient(
            endpoint="https://models.inference.ai.azure.com",
            credential=AzureKeyCredential(github_token),
        )
    
    def fetch_ohlc(self, symbol, period="1mo", interval="15m"):
        """Fetch OHLC data"""
        try:
            # Convert NSE symbol if needed
            if not symbol.endswith('.NS'):
                symbol = symbol + ".NS"
            
            data = yf.download(symbol, period=period, interval=interval, progress=False)
            return data
        except Exception as e:
            logger.error(f"Failed to fetch OHLC: {e}")
            return None
    
    def calculate_indicators(self, df):
        """Calculate all technical indicators"""
        try:
            # Simple Moving Averages
            df['SMA_9'] = SMAIndicator(df['Close'], window=9).sma_indicator()
            df['SMA_20'] = SMAIndicator(df['Close'], window=20).sma_indicator()
            df['SMA_50'] = SMAIndicator(df['Close'], window=50).sma_indicator()
            
            # EMA
            df['EMA_12'] = EMAIndicator(df['Close'], window=12).ema_indicator()
            
            # RSI
            rsi = RSIIndicator(df['Close'], window=14)
            df['RSI'] = rsi.rsi()
            
            # MACD
            macd = MACD(df['Close'], window_slow=26, window_fast=12, window_sign=9)
            df['MACD'] = macd.macd()
            df['MACD_Signal'] = macd.macd_signal()
            
            # Stochastic
            stoch = StochasticOscillator(df['High'], df['Low'], df['Close'], window=14)
            df['Stoch_K'] = stoch.stoch()
            df['Stoch_D'] = stoch.stoch_signal()
            
            # Bollinger Bands
            bb = BollingerBands(df['Close'], window=20, window_dev=2)
            df['BB_High'] = bb.bollinger_hband()
            df['BB_Low'] = bb.bollinger_lband()
            df['BB_Mid'] = bb.bollinger_mavg()
            
            # ATR
            atr = AverageTrueRange(df['High'], df['Low'], df['Close'], window=14)
            df['ATR'] = atr.average_true_range()
            
            # Volume indicators
            df['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
            df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA']
            
            return df
        except Exception as e:
            logger.error(f"Indicator calculation failed: {e}")
            return None
    
    def detect_patterns(self, df):
        """Detect chart patterns"""
        patterns = []
        
        try:
            latest = df.iloc[-1]
            prev = df.iloc[-2]
            
            # Support & Resistance
            support = df['Low'].rolling(window=20).min().iloc[-1]
            resistance = df['High'].rolling(window=20).max().iloc[-1]
            
            # Breakout signals
            if latest['Close'] > resistance:
                patterns.append("🔴 BREAKOUT ABOVE RESISTANCE")
            elif latest['Close'] < support:
                patterns.append("🔵 BREAKDOWN BELOW SUPPORT")
            
            # RSI signals
            if latest['RSI'] > 70:
                patterns.append("⚠️ RSI OVERBOUGHT (>70) - Consider selling")
            elif latest['RSI'] < 30:
                patterns.append("✅ RSI OVERSOLD (<30) - Consider buying")
            
            # MACD crossover
            if prev['MACD'] < prev['MACD_Signal'] and latest['MACD'] > latest['MACD_Signal']:
                patterns.append("📈 MACD BULLISH CROSSOVER")
            elif prev['MACD'] > prev['MACD_Signal'] and latest['MACD'] < latest['MACD_Signal']:
                patterns.append("📉 MACD BEARISH CROSSOVER")
            
            # Moving average alignment
            if latest['Close'] > latest['SMA_9'] > latest['SMA_20'] > latest['SMA_50']:
                patterns.append("💪 STRONG UPTREND - All SMAs aligned")
            elif latest['Close'] < latest['SMA_9'] < latest['SMA_20'] < latest['SMA_50']:
                patterns.append("📉 STRONG DOWNTREND - All SMAs aligned")
            
            # Volume confirmation
            if latest['Volume_Ratio'] > 1.5:
                patterns.append("📊 HIGH VOLUME - Move is confirmed")
            
            return patterns if patterns else ["No clear patterns detected"]
            
        except Exception as e:
            logger.error(f"Pattern detection failed: {e}")
            return []
    
    def analyze_with_ai(self, symbol, df):
        """Use AI to analyze chart following professional trading rules"""
        try:
            latest = df.iloc[-1]
            
            analysis_data = f"""
Symbol: {symbol}
Current Price: {latest['Close']:.2f}

TECHNICAL INDICATORS:
- RSI(14): {latest['RSI']:.2f}
- MACD: {latest['MACD']:.4f} vs Signal: {latest['MACD_Signal']:.4f}
- Stochastic K: {latest['Stoch_K']:.2f}
- ATR: {latest['ATR']:.2f}
- Volume: {latest['Volume']:.0f}
- Volume Avg: {latest['Volume_SMA']:.0f}
- Volume Ratio: {latest['Volume_Ratio']:.2f}

LEVELS:
- 24h High: {df['High'].tail(96).max():.2f}
- 24h Low: {df['Low'].tail(96).min():.2f}
- Support: {df['Low'].rolling(window=20).min().iloc[-1]:.2f}
- Resistance: {df['High'].rolling(window=20).max().iloc[-1]:.2f}
- VWAP: {(df['Close'].rolling(window=20).mean().iloc[-1]):.2f} (approx)

MOVING AVERAGES:
- SMA 9: {latest['SMA_9']:.2f}
- SMA 20: {latest['SMA_20']:.2f}
- SMA 50: {latest['SMA_50']:.2f}
"""
            
            prompt = f"""Analyze this chart using PROFESSIONAL TRADER RULES:

{analysis_data}

DECISION RULES:
BUY IF:
   - Price breaking resistance + Volume spike 1.5x average + RSI 55-70 + Price above SMA50
   - Risk to SL: maximum 30 rupees
   - Profit target: minimum 100 rupees

SELL IF:
   - Price breaking support + Volume spike 1.5x average + RSI below 45 + Price below SMA50
   - Risk to SL: maximum 30 rupees
   - Profit target: minimum 100 rupees

NO TRADE IF:
   - No clear breakout
   - Volume not spiked
   - Sideways market (RSI 45-55)
   - Risk/Reward not favorable

Provide:
1. Setup Quality (Strong/Moderate/Weak)
2. Action (BUY/SELL/NO TRADE)
3. Entry Price
4. Stop Loss
5. Target
6. Confidence (0-100%)
7. Reasoning"""
            
            response = self.client.complete(
                model="gpt-4o",
                max_tokens=600,
                system="""You are a DISCIPLINED professional technical analyst.
Follow STRICT rules:
- Only recommend trades with confirmed breakout setups
- Volume must spike 1.5x average
- Risk limited to 25-30 rupees per trade
- Target must be 100+ rupees profit
- If setup is weak, recommend NO TRADE
- Think like risk manager, not gambler""",
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"AI analysis failed: {e}")
            return None
    
    def create_chart(self, symbol, df, output_file=None):
        """Create interactive chart with indicators"""
        try:
            fig = go.Figure()
            
            # Candlestick
            fig.add_trace(go.Candlestick(
                x=df.index,
                open=df['Open'],
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                name='OHLC'
            ))
            
            # SMAs
            fig.add_trace(go.Scatter(x=df.index, y=df['SMA_9'], name='SMA 9', line=dict(color='blue', width=1)))
            fig.add_trace(go.Scatter(x=df.index, y=df['SMA_20'], name='SMA 20', line=dict(color='orange', width=1)))
            fig.add_trace(go.Scatter(x=df.index, y=df['SMA_50'], name='SMA 50', line=dict(color='red', width=1)))
            
            # Update layout
            fig.update_layout(
                title=f'{symbol} - Intraday Analysis',
                yaxis_title='Price',
                template='plotly_dark',
                xaxis_rangeslider_visible=False,
                height=600
            )
            
            if output_file:
                fig.write_html(output_file)
                logger.info(f"Chart saved: {output_file}")
            
            return fig
            
        except Exception as e:
            logger.error(f"Chart creation failed: {e}")
            return None
    
    def full_analysis(self, symbol):
        """Run complete analysis"""
        logger.info(f"Analyzing {symbol}...")
        
        # Fetch data
        df = self.fetch_ohlc(symbol)
        if df is None or df.empty:
            logger.error(f"No data for {symbol}")
            return None
        
        # Calculate indicators
        df = self.calculate_indicators(df)
        
        # Detect patterns
        patterns = self.detect_patterns(df)
        
        # AI analysis
        ai_analysis = self.analyze_with_ai(symbol, df)
        
        # Create chart
        chart = self.create_chart(symbol, df, f"charts/{symbol.replace('.NS', '')}_chart.html")
        
        return {
            'symbol': symbol,
            'current_price': df.iloc[-1]['Close'],
            'patterns': patterns,
            'ai_analysis': ai_analysis,
            'indicators': {
                'RSI': df.iloc[-1]['RSI'],
                'MACD': df.iloc[-1]['MACD'],
                'ATR': df.iloc[-1]['ATR'],
                'Volume_Ratio': df.iloc[-1]['Volume_Ratio']
            }
        }


# Test analyzer
if __name__ == "__main__":
    analyzer = ChartAnalyzer()
    result = analyzer.full_analysis('RELIANCE')
    if result:
        print("\n" + "="*60)
        print(f"CHART ANALYSIS: {result['symbol']}")
        print("="*60)
        print(f"Price: ₹{result['current_price']:.2f}")
        print(f"\nPatterns Detected:")
        for pattern in result['patterns']:
            print(f"  {pattern}")
        print(f"\nAI Analysis:")
        print(result['ai_analysis'])
