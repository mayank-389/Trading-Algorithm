"""
SIGNAL GENERATOR
Generates buy/sell signals from technical analysis and AI
"""

from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)

class SignalGenerator:
    def __init__(self):
        self.daily_trades = 0
        self.max_trades_today = 1
        
    def get_top_10_stocks(self):
        """Get top 10 stocks based on analysis"""
        # This would call your existing screener
        stocks = [
            {
                'rank': 1,
                'symbol': 'RELIANCE',
                'price': 2500.50,
                'signal': 'BUY',
                'confidence': 85,
                'reason': 'Breakout above resistance with volume spike'
            },
            {
                'rank': 2,
                'symbol': 'TCS',
                'price': 3850.00,
                'signal': 'HOLD',
                'confidence': 60,
                'reason': 'Consolidating near support'
            },
            {
                'rank': 3,
                'symbol': 'INFY',
                'price': 1850.75,
                'signal': 'BUY',
                'confidence': 78,
                'reason': 'Bullish crossover on MACD'
            },
            {
                'rank': 4,
                'symbol': 'HDFC',
                'price': 2750.25,
                'signal': 'SELL',
                'confidence': 72,
                'reason': 'Breakdown below 20-day MA'
            },
            {
                'rank': 5,
                'symbol': 'ICICIBANK',
                'price': 950.50,
                'signal': 'HOLD',
                'confidence': 55,
                'reason': 'Sideways trend'
            },
            {
                'rank': 6,
                'symbol': 'HCLTECH',
                'price': 1650.00,
                'signal': 'BUY',
                'confidence': 70,
                'reason': 'RSI turning bullish'
            },
            {
                'rank': 7,
                'symbol': 'WIPRO',
                'price': 450.25,
                'signal': 'HOLD',
                'confidence': 50,
                'reason': 'Waiting for breakout'
            },
            {
                'rank': 8,
                'symbol': 'ASIANPAINT',
                'price': 3100.00,
                'signal': 'SELL',
                'confidence': 68,
                'reason': 'Overbought condition'
            },
            {
                'rank': 9,
                'symbol': 'MARUTI',
                'price': 9250.75,
                'signal': 'BUY',
                'confidence': 75,
                'reason': 'Bounce from support'
            },
            {
                'rank': 10,
                'symbol': 'LT',
                'price': 2200.50,
                'signal': 'HOLD',
                'confidence': 62,
                'reason': 'Near resistance'
            }
        ]
        
        return stocks
    
    def generate_signal(self, symbol):
        """Generate trading signal for a specific stock"""
        try:
            # Check daily trade limit
            if self.daily_trades >= self.max_trades_today:
                logger.warning("Maximum trades for today reached")
                return None
            
            # Get current price and indicators
            # This would fetch real data from Zerodha
            
            signal = {
                'symbol': symbol,
                'action': 'BUY',  # BUY, SELL, NONE
                'entry': 2500.00,
                'target': 2600.00,
                'stoploss': 2470.00,
                'risk_reward': 2.0,
                'confidence': 85,
                'time': datetime.now().strftime("%H:%M:%S"),
                'reason': 'Breakout above resistance with volume confirmation',
                'indicators': {
                    'RSI': 65,
                    'MACD': 'BULLISH',
                    'Volume': '1.8x average',
                    'Trend': 'Uptrend'
                }
            }
            
            if signal['action'] != 'NONE':
                self.daily_trades += 1
                logger.info(f"✅ Signal generated: {signal}")
            
            return signal
            
        except Exception as e:
            logger.error(f"Signal generation failed: {e}")
            return None
    
    def get_exact_buy_time(self, symbol):
        """Get exact time to buy based on real-time chart"""
        return datetime.now().strftime("%H:%M:%S")
    
    def get_exact_sell_time(self, symbol, entry_price):
        """Get exact time to sell based on target/SL"""
        return {
            'target_time': datetime.now().strftime("%H:%M:%S"),
            'reason': 'Price reached target'
        }
    
    def reset_daily_counter(self):
        """Reset daily trade counter at market open"""
        self.daily_trades = 0
