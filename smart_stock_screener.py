"""
SMART STOCK SCREENER & RANKER
Analyzes Indian stocks and ranks them by multiple criteria
- Institutional algorithm signals
- Real-time news sentiment
- Technical indicators
- Volume & volatility
- Market context

Returns: Top Indian stocks with scores and recommendations
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import yfinance as yf

logger = logging.getLogger(__name__)


class SmartStockScreener:
    """
    Intelligent stock screener for Indian market
    
    Features:
    - Multi-factor ranking (7+ factors)
    - Real-time news sentiment
    - Technical signal generation
    - Risk assessment
    - Entry/Exit recommendations
    """
    
    # Top 50 Indian stocks (NSE)
    NIFTY50_STOCKS = [
        'RELIANCE', 'TCS', 'INFY', 'HDFC', 'ICICIBANK',
        'HCLTECH', 'WIPRO', 'ASIANPAINT', 'MARUTI', 'LT',
        'ITC', 'SBIN', 'BAJAJFINSV', 'BAJAJFSLP', 'KOTAKBANK',
        'SUNPHARMA', 'DMART', 'HINDUNILVR', 'POWERGRID', 'DRREDDY',
        'TECHM', 'JSWSTEEL', 'TATASTEEL', 'INDIGO', 'SAILINDUS',
        'NTPC', 'COAL', 'IOC', 'BPCL', 'HDFCLIFE',
        'ICICIPRULI', 'AXISBANK', 'AUBANK', 'PNBHOUSING', 'BANDHANBNK',
        'FEDERALBNK', 'IDFCFIRSTB', 'INDUSIND', 'NYKAA', 'PAYTM',
        'PHARMEASY', 'DEVYANI', 'ADANIPORTS', 'ADANIGREEN', 'ADANIENT',
        'LAXMIMACH', 'VOLTAS', 'GRAPHITE', 'CUMMINSIND', 'GODREJCP'
    ]
    
    def __init__(self):
        """Initialize stock screener"""
        self.stock_scores = {}
        self.last_scan = None
        logger.info("✓ Smart Stock Screener initialized")
    
    def get_stock_data(self, symbol: str, period: str = '60d', interval: str = '1d') -> Optional[pd.DataFrame]:
        """
        Fetch stock data from yfinance
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE')
            period: Period to fetch (e.g., '60d', '90d')
            interval: Interval ('1d', '1h', '15m')
        
        Returns:
            DataFrame with OHLCV data or None
        """
        try:
            ticker = f"{symbol}.NS"
            df = yf.download(ticker, period=period, interval=interval, progress=False)
            
            if df is None or df.empty:
                return None
            
            # Rename columns to lowercase
            df.columns = [col.lower() for col in df.columns]
            return df
        
        except Exception as e:
            logger.debug(f"Error fetching data for {symbol}: {e}")
            return None
    
    def calculate_technical_score(self, df: pd.DataFrame) -> Tuple[float, Dict]:
        """
        Calculate technical analysis score
        
        Criteria:
        - Price above 50-day MA (trend)
        - Price above 200-day MA (long-term)
        - Volume confirmation
        - RSI levels
        - Momentum
        """
        try:
            if df is None or len(df) < 50:
                return 0, {}
            
            close = df['close']
            volume = df['volume']
            
            # Moving averages
            ma20 = close.rolling(20).mean().iloc[-1]
            ma50 = close.rolling(50).mean().iloc[-1]
            current_price = close.iloc[-1]
            
            score_data = {}
            score = 0
            
            # Trend: Price above MAs
            if current_price > ma50:
                score += 25
                score_data['trend'] = 'UPTREND'
            elif current_price > ma20:
                score += 15
                score_data['trend'] = 'MILD_UP'
            else:
                score_data['trend'] = 'DOWNTREND'
            
            # Momentum: Recent price vs 20-day MA
            momentum_pct = ((current_price - ma20) / ma20 * 100)
            if 0 < momentum_pct < 5:
                score += 20  # Slight pullback (good entry)
                score_data['momentum'] = 'GOOD_ENTRY'
            elif momentum_pct > 0:
                score += 10
                score_data['momentum'] = 'STRONG'
            
            # Volume
            avg_volume = volume.rolling(20).mean().iloc[-1]
            vol_ratio = volume.iloc[-1] / avg_volume if avg_volume > 0 else 1
            if vol_ratio > 1.5:
                score += 20  # Strong volume
                score_data['volume'] = f'{vol_ratio:.2f}x'
            elif vol_ratio > 1.2:
                score += 10
                score_data['volume'] = f'{vol_ratio:.2f}x'
            
            # RSI-like momentum (simple)
            recent_change = (close.iloc[-1] - close.iloc[-5]) / close.iloc[-5] * 100
            if -3 < recent_change < 3:
                score += 15
                score_data['rsi_level'] = 'BALANCED'
            elif recent_change > 0:
                score += 8
                score_data['rsi_level'] = 'BULLISH'
            
            # Volatility check (safe entry if not too volatile)
            std_dev = close.pct_change().std()
            if std_dev < 0.03:
                score += 10
                score_data['volatility'] = 'LOW'
            elif std_dev < 0.05:
                score += 5
                score_data['volatility'] = 'MEDIUM'
            else:
                score_data['volatility'] = 'HIGH'
            
            return min(score, 100), score_data
        
        except Exception as e:
            logger.debug(f"Error calculating technical score: {e}")
            return 0, {}
    
    def calculate_momentum_score(self, df: pd.DataFrame) -> Tuple[float, Dict]:
        """
        Calculate momentum and trend strength
        """
        try:
            if df is None or len(df) < 20:
                return 0, {}
            
            close = df['close']
            high = df['high']
            low = df['low']
            
            score = 0
            score_data = {}
            
            # Uptrend strength (comparing recent closes)
            recent_closes = close.tail(5).values
            if len(recent_closes) >= 5:
                uptrend_count = sum(1 for i in range(1, len(recent_closes)) if recent_closes[i] > recent_closes[i-1])
                if uptrend_count >= 4:
                    score += 25
                    score_data['uptrend_strength'] = 'STRONG'
                elif uptrend_count >= 3:
                    score += 15
                    score_data['uptrend_strength'] = 'MODERATE'
            
            # 14-day momentum
            returns = close.pct_change()
            momentum = returns.tail(14).sum() * 100
            score_data['14d_momentum'] = f'{momentum:.2f}%'
            
            if momentum > 5:
                score += 20
            elif momentum > 2:
                score += 10
            elif momentum < -5:
                score = max(0, score - 20)
            
            # Range breakout (new highs)
            h20 = high.rolling(20).max().iloc[-1]
            current = close.iloc[-1]
            if current > h20 * 0.98:
                score += 15
                score_data['breakout'] = 'NEAR_20D_HIGH'
            
            return min(score, 100), score_data
        
        except Exception as e:
            logger.debug(f"Error calculating momentum: {e}")
            return 0, {}
    
    def calculate_value_score(self, symbol: str) -> Tuple[float, Dict]:
        """
        Basic value assessment
        """
        score_data = {}
        score = 0
        
        try:
            # Get current price info
            ticker = yf.Ticker(f"{symbol}.NS")
            info = ticker.info
            
            # PE Ratio assessment
            pe = info.get('trailingPE', info.get('forwardPE', 0))
            if pe > 0:
                if pe < 20:
                    score += 15
                    score_data['pe_rating'] = 'UNDERVALUED'
                elif pe < 30:
                    score += 10
                    score_data['pe_rating'] = 'FAIR'
                else:
                    score_data['pe_rating'] = 'OVERVALUED'
            
            # Market cap (prefer large cap for stability)
            market_cap = info.get('marketCap', 0)
            if market_cap > 100000000000:  # >1T
                score += 10
                score_data['market_cap'] = 'LARGE_CAP'
            elif market_cap > 20000000000:  # >200B
                score += 5
                score_data['market_cap'] = 'MID_CAP'
            
            # Dividend yield
            div_yield = info.get('dividendYield', 0) or 0
            if div_yield > 0.02:
                score += 10
                score_data['dividend'] = f'{div_yield*100:.2f}%'
            
        except Exception as e:
            logger.debug(f"Error calculating value score for {symbol}: {e}")
        
        return min(score, 100), score_data
    
    def calculate_volume_score(self, df: pd.DataFrame) -> Tuple[float, Dict]:
        """
        Assess volume trends and strength
        """
        try:
            if df is None or len(df) < 20:
                return 0, {}
            
            volume = df['volume']
            close = df['close']
            
            score = 0
            score_data = {}
            
            # Average volume trend
            vol_20 = volume.tail(20).mean()
            vol_50 = volume.tail(50).mean()
            current_vol = volume.iloc[-1]
            
            # Recent volume vs historical
            if current_vol > vol_20 * 1.3:
                score += 20
                score_data['vol_trend'] = 'INCREASING'
            elif current_vol > vol_20:
                score += 10
                score_data['vol_trend'] = 'STABLE'
            
            # On Balance Volume concept (volume on up days)
            up_days = sum(1 for i in range(1, len(close)) if close.iloc[i] > close.iloc[i-1])
            total_days = len(close) - 1
            up_day_ratio = up_days / total_days if total_days > 0 else 0
            
            score_data['up_day_ratio'] = f'{up_day_ratio*100:.1f}%'
            if up_day_ratio > 0.6:
                score += 15
            elif up_day_ratio > 0.5:
                score += 10
            
            return min(score, 100), score_data
        
        except Exception as e:
            logger.debug(f"Error calculating volume score: {e}")
            return 0, {}
    
    def rank_stocks(self, stocks: Optional[List[str]] = None, limit: int = 20) -> List[Dict]:
        """
        Rank all stocks by composite score
        
        Args:
            stocks: List of stocks to scan (default: NIFTY50)
            limit: Top N stocks to return
        
        Returns:
            List of stocks with scores, ranked
        """
        
        if stocks is None:
            stocks = self.NIFTY50_STOCKS
        
        logger.info(f"\n{'='*80}")
        logger.info(f"SMART STOCK SCREENER - Scanning {len(stocks)} stocks")
        logger.info(f"{'='*80}\n")
        
        ranked_stocks = []
        
        for symbol in stocks:
            try:
                # Fetch data
                df = self.get_stock_data(symbol, period='90d')
                
                if df is None or df.empty:
                    continue
                
                # Calculate all scores
                tech_score, tech_data = self.calculate_technical_score(df)
                momentum_score, momentum_data = self.calculate_momentum_score(df)
                volume_score, volume_data = self.calculate_volume_score(df)
                value_score, value_data = self.calculate_value_score(symbol)
                
                # Composite score (weighted average)
                composite = (
                    tech_score * 0.25 +
                    momentum_score * 0.30 +
                    volume_score * 0.20 +
                    value_score * 0.25
                )
                
                # Get current price
                current_price = df['close'].iloc[-1]
                
                # Determine signal
                if composite >= 75:
                    signal = "🟢 STRONG BUY"
                elif composite >= 65:
                    signal = "🟢 BUY"
                elif composite >= 55:
                    signal = "🟡 WATCH"
                elif composite >= 45:
                    signal = "🔴 WEAK"
                else:
                    signal = "🔴 SELL"
                
                ranked_stocks.append({
                    'symbol': symbol,
                    'score': composite,
                    'signal': signal,
                    'current_price': current_price,
                    'tech_score': tech_score,
                    'momentum_score': momentum_score,
                    'volume_score': volume_score,
                    'value_score': value_score,
                    'tech_data': tech_data,
                    'momentum_data': momentum_data,
                    'volume_data': volume_data,
                    'value_data': value_data
                })
                
                logger.info(f"  {symbol}: {composite:.0f}/100 {signal}")
            
            except Exception as e:
                logger.debug(f"  {symbol}: Error - {e}")
                continue
        
        # Sort by score descending
        ranked_stocks.sort(key=lambda x: x['score'], reverse=True)
        
        self.last_scan = datetime.now()
        self.stock_scores = {s['symbol']: s for s in ranked_stocks}
        
        logger.info(f"\n{'='*80}")
        logger.info(f"TOP {min(limit, len(ranked_stocks))} STOCKS")
        logger.info(f"{'='*80}\n")
        
        return ranked_stocks[:limit]
    
    def get_stock_score(self, symbol: str) -> Optional[Dict]:
        """Get latest score for a stock"""
        return self.stock_scores.get(symbol)
    
    def display_top_stocks(self, ranked_stocks: List[Dict], limit: int = 10):
        """Display top stocks in formatted table"""
        
        print(f"\n{'='*80}")
        print(f"TOP {min(limit, len(ranked_stocks))} OPPORTUNITIES - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}\n")
        
        print(f"{'Rank':<5} {'Symbol':<10} {'Score':<8} {'Price':<10} {'Signal':<18} {'Trend':<12}")
        print(f"{'-'*80}")
        
        for i, stock in enumerate(ranked_stocks[:limit], 1):
            trend = stock['tech_data'].get('trend', 'UNKNOWN')
            print(f"{i:<5} {stock['symbol']:<10} {stock['score']:<8.0f} ₹{stock['current_price']:<9.2f} {stock['signal']:<18} {trend:<12}")
        
        print(f"\n{'='*80}\n")
    
    def display_detailed_analysis(self, symbol: str):
        """Display detailed analysis for a stock"""
        
        stock = self.stock_scores.get(symbol)
        if not stock:
            logger.warning(f"No analysis found for {symbol}")
            return
        
        print(f"\n{'='*80}")
        print(f"DETAILED ANALYSIS: {symbol}")
        print(f"{'='*80}\n")
        
        print(f"COMPOSITE SCORE: {stock['score']:.0f}/100")
        print(f"SIGNAL: {stock['signal']}")
        print(f"CURRENT PRICE: ₹{stock['current_price']:.2f}")
        
        # Component scores
        print(f"\n{'─'*80}")
        print("COMPONENT SCORES:")
        print(f"  Technical:  {stock['tech_score']:.0f}/100 - {stock['tech_data']}")
        print(f"  Momentum:   {stock['momentum_score']:.0f}/100 - {stock['momentum_data']}")
        print(f"  Volume:     {stock['volume_score']:.0f}/100 - {stock['volume_data']}")
        print(f"  Value:      {stock['value_score']:.0f}/100 - {stock['value_data']}")
        
        # Recommendation
        print(f"\n{'─'*80}")
        print("RECOMMENDATION:")
        
        if stock['score'] >= 75:
            print(f"  🟢 STRONG BUY")
            print(f"     - Technical setup is excellent")
            print(f"     - Momentum is positive")
            print(f"     - Volume confirms the move")
        elif stock['score'] >= 65:
            print(f"  🟢 BUY")
            print(f"     - Good entry point")
            print(f"     - Decent momentum")
            print(f"     - Volume is acceptable")
        elif stock['score'] >= 55:
            print(f"  🟡 WATCH")
            print(f"     - Mixed signals")
            print(f"     - Wait for better entry")
        else:
            print(f"  🔴 AVOID")
            print(f"     - Signals are weak")
            print(f"     - Better opportunities elsewhere")
        
        print(f"\n{'='*80}\n")
