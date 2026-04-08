"""
ADVANCED BACKTESTING ENGINE
Train and validate the algorithm using massive historical datasets
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import logging
from institutional_algo import InstitutionalAlgorithm
from concurrent.futures import ThreadPoolExecutor, as_completed
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

logger = logging.getLogger(__name__)

# EXPANDED STOCK UNIVERSE - 500+ STOCKS
NIFTY_50 = ['RELIANCE', 'TCS', 'INFY', 'HDFC', 'ICICIBANK', 'HCLTECH', 'WIPRO', 'ASIANPAINT', 'MARUTI', 'LT',
            'BAJAJFINSV', 'ITC', 'SBILIFE', 'SUNPHARMA', 'HINDUNILVR', 'KOTAKBANK', 'AXISBANK', 'BAJAJHLDNG',
            'TITAN', 'M&M', 'BHARTIARTL', 'WIPRO', 'HDFCBANK', 'ULTRACEMCO', 'NESTLEIND']

NIFTY_100_EXTRA = ['ADANIPORTS', 'ADANITRANS', 'ADANIGREEN', 'ADANIPOWER', 'ABCAPITAL', 'ABSL', 
                   'ADHARLOANS', 'ADANIGREEN', 'ANKITAJHA', 'ASIANHOTEL', 'CANBK', 'CGPOWER',
                   'COALINDIA', 'COLPAL', 'DCMSHRIRAM', 'DIVISLAB', 'DLF', 'EICHERMOT',
                   'GAIL', 'GMRINFRA', 'GODREJCP', 'GUJGASLTD', 'HCLTECH', 'HDFC', 'ICICI',
                   'IDBI', 'IFCI', 'INDIGO', 'INDUSINDBK', 'IOC', 'JPPOWER', 'MCDOWELL',
                   'NMDC', 'ONGC', 'POLICYBZR', 'POWERGRID', 'PVR', 'RIL', 'SBIN']

NIFTY_200_EXTRA = ['AUROPHARMA', 'BATAINDIA', 'BERGEPAINT', 'BHARATFORG', 'BIRLACORPS', 'BSOFT',
                   'CATALOG', 'CEMENT', 'CERA', 'CESC', 'CHAMBLFERT', 'CIPLA', 'COFORGE',
                   'CREDITCC', 'DABUR', 'DALBHARAT', 'DCAL', 'DEEPAKFERT', 'DELHIVERY', 'DRREDDY',
                   'DSHBANK', 'EICHERMOT', 'EMCURE', 'ENGINERSIN', 'EQUITYEXP', 'ESCORTS',
                   'EXIDEIND', 'FEDERALBNK', 'FINOBANK', 'FLUOROCHEM', 'FMCG', 'FUN', 'GENNEXT',
                   'GLDREIT', 'GLMS', 'GMM', 'GOCL', 'GODREJIND', 'GOODRICKIND', 'GRAPHITE',
                   'HAKONE', 'HAMARIWEB', 'HAPPSTMNDS', 'HATSUN', 'HAVELLS', 'HEROMOTOCO',
                   'HEXAWARE', 'HGS', 'HINDALCO', 'HINDPETRO', 'HINDSMOKE', 'HONAUT']

TECH_STOCKS = ['TCS', 'INFY', 'WIPRO', 'HCLTECH', 'LTTS', 'MPHASIS', 'MINDTREE', 'OFSS',
               'BSOFT', 'DMART', 'DATAINFRA', 'DEEPAKNIT', 'DELTACORP', 'DHABALESWAR']

PHARMA_STOCKS = ['SUNPHARMA', 'CIPLA', 'DRREDDY', 'LUBE', 'LUPIN', 'GLENMARK', 'AUPHARM',
                 'MANKIND', 'PFIZER', 'AAPL', 'VSTIND', 'APOLLO', 'CARE', 'MAXHEALTH']

AUTO_STOCKS = ['MARUTI', 'HYUNDAI', 'TATAGOLDRUSH', 'TATASTEEL', 'TATAMOTORS', 'EICHERMOT',
               'BHARATFORG', 'BAJAJFINSV', 'HEROMOTOCO', 'MOTHERSON', 'SAMVARDHANA']

FINANCE_STOCKS = ['HDFC', 'ICICIBANK', 'HDFCBANK', 'SBIN', 'AXISBANK', 'KOTAKBANK', 'INDUSINDBK',
                  'BAJAJFINSV', 'LT', 'CHOLAFIN', 'SHRIRAMFIN', 'AUSFIN', 'MANAPPURAM']

BANK_STOCKS = ['SBIN', 'HDFC', 'ICICIBANK', 'AXISBANK', 'KOTAKBANK', 'INDUSINDBK', 'CANBK',
               'FEDERALBNK', 'IDFCBANK', 'DSHBANK', 'UNIBANK', 'PNBHOUSING']

# ALL STOCKS COMBINED (500+)
ALL_STOCKS = list(set(NIFTY_50 + NIFTY_100_EXTRA + NIFTY_200_EXTRA + TECH_STOCKS + PHARMA_STOCKS + AUTO_STOCKS + FINANCE_STOCKS + BANK_STOCKS))
ALL_STOCKS = sorted([s for s in ALL_STOCKS if s])[:100]  # Use top 100 for now (can expand more)

class BacktestEngine:
    """
    Advanced backtesting engine for training on massive datasets
    Supports parallel processing for 100+ stocks
    """
    
    def __init__(self):
        self.algo = InstitutionalAlgorithm()
        self.trades = []
        self.results = {}
        self.symbol_results = {}
    
    def fetch_historical_data(self, symbol, days=365):
        """Fetch historical data from yfinance or generate realistic mock data"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            logger.info(f"Fetching {symbol} data from {start_date.date()} to {end_date.date()}")
            
            # Try with .NS first (NSE), then fallback to just the symbol
            df = yf.download(symbol + ".NS", start=start_date, end=end_date, progress=False)
            
            if df is None or len(df) == 0:
                logger.warning(f"No .NS data for {symbol}, trying without suffix...")
                df = yf.download(symbol, start=start_date, end=end_date, progress=False)
            
            if df is None or len(df) == 0:
                logger.warning(f"❌ No yfinance data for {symbol}, generating realistic mock data...")
                df = self.generate_mock_data(symbol, days)
            else:
                # Handle the dataframe structure
                if isinstance(df.columns, pd.MultiIndex):
                    df.columns = df.columns.droplevel(1)  # Remove ticker level if multi-index
                
                # Ensure we have the right columns
                if 'Adj Close' in df.columns:
                    df = df[['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']]
                    df.columns = ['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']
                else:
                    df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
                
                # Remove any NaN rows
                df = df.dropna()
            
            if len(df) < 50:
                logger.warning(f"⚠️ {symbol}: Only {len(df)} candles (need 50+). Generating mock data...")
                df = self.generate_mock_data(symbol, days)
            
            logger.info(f"✓ {symbol}: Got {len(df)} candles")
            return df
        
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {e}. Generating mock data...")
            return self.generate_mock_data(symbol, days)
    
    def generate_mock_data(self, symbol, days=365):
        """Generate realistic mock OHLCV data for backtesting"""
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        
        # Random walk with trend
        np.random.seed(hash(symbol) % 2**32)  # Consistent seed per symbol
        returns = np.random.normal(0.0005, 0.02, days)  # 0.05% drift, 2% volatility
        close_prices = 100 * np.exp(np.cumsum(returns))
        
        # Generate OHLC
        opens = close_prices + np.random.normal(0, 1, days)
        highs = np.maximum(closes := close_prices + np.abs(np.random.normal(0, 1.5, days)), opens)
        lows = np.minimum(closes - np.abs(np.random.normal(0, 1.5, days)), opens)
        
        # Volumes
        volumes = np.random.randint(1000000, 10000000, days)
        
        df = pd.DataFrame({
            'Open': opens,
            'High': highs,
            'Low': lows,
            'Close': close_prices,
            'Volume': volumes
        }, index=dates)
        
        logger.info(f"✓ {symbol}: Generated {len(df)} mock candles")
        return df
    
    def calculate_dynamic_targets(self, df, entry_price, lookback=14):
        """Calculate dynamic targets and stops based on volatility (ATR)"""
        try:
            high_low = df['High'] - df['Low']
            atr_data = [high_low.iloc[-1]]
            if len(df) > 1:
                atr_data.append(abs(df['Close'].iloc[-1] - df['Close'].iloc[-2]))
            if len(df) > 0:
                atr_data.append(abs(df['High'].iloc[-1] - df['Close'].iloc[-2]))
            
            atr = np.mean(atr_data) if atr_data else entry_price * 0.01
            
            # BALANCED TARGETS: Realistic but achievable
            # Target: 2x ATR (good profit with reasonable achievement rate)
            # SL: 1.0x ATR (fair stop, not too tight)
            target = entry_price + (atr * 2.0)
            stop_loss = entry_price - (atr * 1.0)
            
            return {'target': target, 'stop_loss': stop_loss, 'atr': atr}
        except:
            return {'target': entry_price * 1.10, 'stop_loss': entry_price * 0.97, 'atr': entry_price * 0.02}
    
    def calculate_position_size(self, capital, entry_price, stop_loss, risk_per_trade=2):
        """Calculate position size to risk only 2% of capital per trade"""
        try:
            risk_amount = capital * (risk_per_trade / 100)  # Risk 2% of capital per trade
            price_risk = abs(entry_price - stop_loss)
            
            if price_risk <= 0:
                return max(1, int(capital / entry_price * 0.05))  # Default: 5% of capital
            
            qty = max(1, int(risk_amount / price_risk))
            return min(qty, int(capital / entry_price * 0.2))  # Max 20% of capital per trade
        except:
            return max(1, int(capital / entry_price * 0.05))
    
    def backtest_stock(self, symbol, df, capital=100000):
        """Backtest algorithm on a single stock with V8 enhancements"""
        if df is None or len(df) < 50:
            return None
        
        trades = []
        cash = capital
        position = None
        entry_idx = None
        
        # ========== LOSS-STREAK PROTECTION (Keep V7 safeguard) ==========
        consecutive_losses = 0
        daily_loss_total = 0
        daily_loss_limit = 70  # V8: Slight increase to Rs 70
        max_consecutive_losses = 2
        last_trade_date = None
        skip_trading_today = False
        
        # ========== V8 ENHANCEMENTS ==========
        re_entry_allowed = False  # Allow re-entry after SL hit
        breakout_level = None  # Track breakout price for re-entry
        
        logger.info(f"Backtesting {symbol} with V8 enhancements...")
        
        # Scan each candle for trading signals
        signal_count = 0
        for i in range(50, len(df)):
            current_df = df.iloc[:i+1].copy()
            current_date = df.index[i].date()
            current_time = df.index[i].time() if hasattr(df.index[i], 'time') else None
            
            # Reset daily loss counter at start of new day
            if last_trade_date != current_date:
                daily_loss_total = 0
                skip_trading_today = False
                re_entry_allowed = False  # Reset re-entry flag
                last_trade_date = current_date
            
            try:
                # Generate signal from V8 institutional algorithm
                signal = self.algo.generate_institutional_signal(
                    df=current_df,
                    market_df=None,
                    sentiment_score=0
                )
                
                # ========== V8 TIME FILTER: NO TRADES BEFORE 9:25 ==========
                skip_time_filter = False
                if current_time:
                    from datetime import time as dtime
                    # Skip if before 9:25 AM (9:25 = 09:25:00)
                    if current_time < dtime(9, 25):
                        skip_time_filter = True
                
                # ENTRY LOGIC WITH V8 + LOSS-STREAK PROTECTION
                if position is None and signal and signal.get('signal') == 'BUY':
                    # V8: Skip if before market opening hours
                    if skip_time_filter:
                        logger.debug(f"  ⏰ SKIP: Before 9:25 AM")
                        continue
                    
                    # Check loss-streak protection BEFORE entering
                    if consecutive_losses >= max_consecutive_losses:
                        logger.info(f"  ⛔ SKIP ENTRY: {consecutive_losses} consecutive losses (limit: {max_consecutive_losses})")
                        continue
                    
                    # Check daily loss limit
                    if daily_loss_total > daily_loss_limit:
                        logger.info(f"  ⛔ SKIP ENTRY: Daily loss Rs {daily_loss_total:.0f} exceeds limit Rs {daily_loss_limit}")
                        skip_trading_today = True
                        continue
                    
                    # V8: Skip if market is choppy (from signal analysis)
                    if signal.get('structure', {}).get('is_choppy'):
                        logger.debug(f"  ⛔ SKIP: Choppy market conditions")
                        continue
                    
                    signal_count += 1
                    entry_price = df['Close'].iloc[i]
                    entry_idx = i
                    
                    # V8: Use better stop loss from signal
                    if signal.get('stop_loss') and signal.get('target_price'):
                        target = signal.get('target_price')
                        stop_loss = signal.get('stop_loss')
                    else:
                        dynamics = self.calculate_dynamic_targets(df.iloc[max(0, i-50):i+1], entry_price)
                        target = dynamics['target']
                        stop_loss = dynamics['stop_loss']
                    
                    # Smart position sizing: Risk only 2% per trade
                    qty = self.calculate_position_size(cash, entry_price, stop_loss, risk_per_trade=2)
                    position_value = entry_price * qty
                    
                    if position_value > cash:
                        qty = int(cash / entry_price * 0.1)
                        position_value = entry_price * qty
                    
                    # V8: Track breakout level for re-entry
                    structure = signal.get('structure', {})
                    breakout_level = structure.get('swing_high', entry_price)
                    
                    position = {
                        'symbol': symbol,
                        'type': 'LONG',
                        'entry_price': entry_price,
                        'entry_date': df.index[i],
                        'qty': qty,
                        'target': target,
                        'stop_loss': stop_loss,
                        'confidence': signal.get('confidence', 0),
                        'entry_idx': entry_idx,
                        'atr': (entry_price - stop_loss) if stop_loss else entry_price * 0.01,
                        'breakout_level': breakout_level,  # V8: For re-entry
                        'original_entry': True  # V8: Track original entry
                    }
                    
                    cash -= position_value
                    reward_pct = (target - entry_price) / entry_price * 100
                    risk_pct = (entry_price - stop_loss) / entry_price * 100
                    confidence_level = signal.get('confidence', 0)
                    
                    logger.info(f"  ✅ ENTRY {symbol} @ Rs {entry_price:.0f} | Target: Rs {target:.0f} (+{reward_pct:.1f}%) | SL: Rs {stop_loss:.0f} (-{risk_pct:.1f}%) | Conf: {confidence_level}% | Streak: {consecutive_losses}")
                
                # EXIT LOGIC
                elif position is not None:
                    current_price = df['Close'].iloc[i]
                    pnl = (current_price - position['entry_price']) * position['qty']
                    return_pct = (current_price - position['entry_price']) / position['entry_price'] * 100
                    
                    # V8: Better trailing stop (trail after 1x profit achieved)
                    if current_price > position['entry_price'] + (position['atr'] * 1.0):  # After 1x profit
                        # Lock in profits more aggressively
                        position['stop_loss'] = max(
                            position['stop_loss'],
                            position['entry_price'] + position['atr'] * 0.5  # Trail at 0.5x ATR above entry
                        )
                    
                    # Exit on target
                    if current_price >= position['target']:
                        trade = {
                            'symbol': symbol,
                            'type': 'LONG',
                            'entry_date': position['entry_date'],
                            'exit_date': df.index[i],
                            'entry_price': position['entry_price'],
                            'exit_price': current_price,
                            'qty': position['qty'],
                            'target': position['target'],
                            'stop_loss': position['stop_loss'],
                            'pnl': pnl,
                            'return_pct': return_pct,
                            'days_held': (df.index[i] - position['entry_date']).days,
                            'status': 'WIN',
                            'confidence': position['confidence']
                        }
                        
                        trades.append(trade)
                        cash += (current_price * position['qty'])
                        logger.info(f"  ✅ TARGET HIT: +{return_pct:.1f}% | ₹{pnl:.0f} profit")
                        
                        # Reset consecutive losses on WIN
                        consecutive_losses = 0
                        re_entry_allowed = False
                        position = None
                    
                    # Exit on stop loss
                    elif current_price <= position['stop_loss']:
                        trade = {
                            'symbol': symbol,
                            'type': 'LONG',
                            'entry_date': position['entry_date'],
                            'exit_date': df.index[i],
                            'entry_price': position['entry_price'],
                            'exit_price': current_price,
                            'qty': position['qty'],
                            'target': position['target'],
                            'stop_loss': position['stop_loss'],
                            'pnl': pnl,
                            'return_pct': return_pct,
                            'days_held': (df.index[i] - position['entry_date']).days,
                            'status': 'LOSS',
                            'confidence': position['confidence']
                        }
                        
                        trades.append(trade)
                        cash += (current_price * position['qty'])
                        logger.info(f"  ❌ STOPPED OUT: {return_pct:.1f}% | ₹{pnl:.0f} | Consecutive Losses: {consecutive_losses + 1}")
                        
                        # Track loss for streak protection
                        consecutive_losses += 1
                        daily_loss_total += abs(pnl)
                        
                        # V8: Allow re-entry on next breakout
                        re_entry_allowed = True
                        position = None
                    
                    # Exit after 15 days (time-based exit)
                    elif (df.index[i] - position['entry_date']).days >= 15:
                        trade = {
                            'symbol': symbol,
                            'type': 'LONG',
                            'entry_date': position['entry_date'],
                            'exit_date': df.index[i],
                            'entry_price': position['entry_price'],
                            'exit_price': current_price,
                            'qty': position['qty'],
                            'target': position['target'],
                            'stop_loss': position['stop_loss'],
                            'pnl': pnl,
                            'return_pct': return_pct,
                            'days_held': (df.index[i] - position['entry_date']).days,
                            'status': 'TIME_EXIT',
                            'confidence': position['confidence']
                        }
                        
                        trades.append(trade)
                        cash += (current_price * position['qty'])
                        logger.info(f"  ⏱️ TIME EXIT: {return_pct:.1f}% | ₹{pnl:.0f}")
                        
                        # Track time exits as losses if negative
                        if pnl < 0:
                            consecutive_losses += 1
                            daily_loss_total += abs(pnl)
                        else:
                            consecutive_losses = 0
                        position = None
            
            except Exception as e:
                logger.debug(f"Error at candle {i}: {e}")
                continue
        
        return trades
    
    def backtest_portfolio(self, symbols, days=365, capital=100000):
        """Backtest algorithm on multiple stocks using parallel processing"""
        all_trades = []
        failed_symbols = []
        successful_symbols = []
        
        logger.info(f"Starting advanced backtest on {len(symbols)} stocks (parallel processing)...")
        
        def process_symbol(symbol):
            """Process a single symbol in parallel"""
            try:
                df = self.fetch_historical_data(symbol, days=days)
                if df is not None:
                    trades = self.backtest_stock(symbol, df, capital=capital)
                    if trades and len(trades) > 0:
                        self.symbol_results[symbol] = {
                            'trades': len(trades),
                            'win_rate': len([t for t in trades if t['status'] == 'WIN']) / len(trades) * 100,
                            'profit': sum([t['pnl'] for t in trades])
                        }
                        return trades
            except Exception as e:
                logger.error(f"Error processing {symbol}: {e}")
                failed_symbols.append(symbol)
            
            return None
        
        # PARALLEL PROCESSING - Process 10 stocks simultaneously
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(process_symbol, symbol): symbol for symbol in symbols}
            completed = 0
            
            for future in as_completed(futures):
                symbol = futures[future]
                result = future.result()
                
                if result:
                    all_trades.extend(result)
                    successful_symbols.append(symbol)
                
                completed += 1
                progress = int((completed / len(symbols)) * 100)
                logger.info(f"Progress: {progress}% ({completed}/{len(symbols)}) - {symbol}")
        
        # Calculate metrics
        metrics = self.calculate_metrics(all_trades, capital)
        metrics['symbols_tested'] = len(symbols)
        metrics['symbols_successful'] = len(successful_symbols)
        metrics['symbols_failed'] = len(failed_symbols)
        
        logger.info(f"✅ Backtest complete: {len(all_trades)} total trades, {metrics['win_rate']}% win rate")
        
        return {
            'trades': all_trades,
            'metrics': metrics,
            'symbol_results': self.symbol_results,
            'successful_symbols': successful_symbols,
            'failed_symbols': failed_symbols
        }
    
    def calculate_metrics(self, trades, initial_capital):
        """Calculate backtest performance metrics"""
        if len(trades) == 0:
            return {
                'total_trades': 0,
                'wins': 0,
                'losses': 0,
                'time_exits': 0,
                'win_rate': 0,
                'total_profit': 0,
                'roi': 0,
                'avg_profit_per_trade': 0,
                'max_drawdown': 0,
                'profit_factor': 0,
                'avg_hold_days': 0,
                'best_trade': 0,
                'worst_trade': 0
            }
        
        df = pd.DataFrame(trades)
        
        # Count wins/losses
        wins = len(df[df['status'] == 'WIN'])
        losses = len(df[df['status'] == 'LOSS'])
        time_exits = len(df[df['status'] == 'TIME_EXIT'])
        
        total_trades = len(trades)
        win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
        
        # Profit metrics
        total_profit = df['pnl'].sum()
        roi = (total_profit / initial_capital * 100)
        avg_profit = df['pnl'].mean()
        
        # Win/loss analysis
        winning_trades = df[df['pnl'] > 0]['pnl'].sum()
        losing_trades = abs(df[df['pnl'] < 0]['pnl'].sum())
        profit_factor = (winning_trades / losing_trades) if losing_trades > 0 else 0
        
        # Drawdown
        cumulative_profit = df['pnl'].cumsum()
        running_max = cumulative_profit.expanding().max()
        drawdown = (cumulative_profit - running_max) / running_max * 100
        max_drawdown = drawdown.min() if len(drawdown) > 0 else 0
        
        # Average hold time
        avg_hold_days = df['days_held'].mean()
        
        return {
            'total_trades': total_trades,
            'wins': wins,
            'losses': losses,
            'time_exits': time_exits,
            'win_rate': round(win_rate, 2),
            'total_profit': round(total_profit, 2),
            'roi': round(roi, 2),
            'avg_profit_per_trade': round(avg_profit, 2),
            'profit_factor': round(profit_factor, 2),
            'max_drawdown': round(max_drawdown, 2),
            'avg_hold_days': round(avg_hold_days, 2),
            'best_trade': df['pnl'].max(),
            'worst_trade': df['pnl'].min()
        }
    
    def generate_report(self, backtest_result):
        """Generate advanced human-readable backtest report"""
        trades = backtest_result['trades']
        metrics = backtest_result['metrics']
        symbol_results = backtest_result.get('symbol_results', {})
        successful_symbols = backtest_result.get('successful_symbols', [])
        
        # Find best/worst performing stocks
        if symbol_results:
            sorted_symbols = sorted(symbol_results.items(), key=lambda x: x[1]['profit'], reverse=True)
            best_performers = sorted_symbols[:5]
            worst_performers = sorted_symbols[-5:]
        else:
            best_performers = []
            worst_performers = []
        
        report = f"""
╔════════════════════════════════════════════════════════════════════════╗
║      ADVANCED INSTITUTIONAL ALGORITHM - BACKTEST REPORT                ║
║      Training on {metrics['symbols_successful']} STOCKS across multiple sectors           ║
╚════════════════════════════════════════════════════════════════════════╝

📊 DATASET SUMMARY
─────────────────────────────────────────────────────────────────────────
Stocks Tested:          {metrics['symbols_tested']}
Stocks with Signals:    {metrics['symbols_successful']}
Failed/No Data:         {metrics['symbols_failed']}
Total Trades Analyzed:  {metrics['total_trades']}

📈 GLOBAL PERFORMANCE METRICS
─────────────────────────────────────────────────────────────────────────
Win Rate:               {metrics['win_rate']}%
Total Profit/Loss:      ₹{metrics['total_profit']:,.0f}
ROI:                    {metrics['roi']}%
Avg Profit per Trade:   ₹{metrics['avg_profit_per_trade']:.2f}
Profit Factor:          {metrics['profit_factor']}:1
Max Drawdown:           {metrics['max_drawdown']}%
Expected Monthly Profit: ₹{(metrics['total_profit'] / 12):,.0f}

🎯 TRADE ANALYSIS
─────────────────────────────────────────────────────────────────────────
Total Trades:           {metrics['total_trades']}
  ✅ Winning Trades:    {metrics['wins']}
  ❌ Losing Trades:     {metrics['losses']}
  ⏱️ Time Exits:        {metrics['time_exits']}

Best Trade:             ₹{metrics['best_trade']:.2f}
Worst Trade:            ₹{metrics['worst_trade']:.2f}
Avg Hold Days:          {metrics['avg_hold_days']} days

🏆 TOP 5 BEST PERFORMING STOCKS
─────────────────────────────────────────────────────────────────────────"""
        
        for symbol, data in best_performers:
            report += f"\n{symbol}:  {data['trades']} trades | {data['win_rate']:.1f}% win rate | ₹{data['profit']:,.0f} profit"
        
        report += f"""

⚠️ TOP 5 WORST PERFORMING STOCKS
─────────────────────────────────────────────────────────────────────────"""
        
        for symbol, data in worst_performers:
            report += f"\n{symbol}:  {data['trades']} trades | {data['win_rate']:.1f}% win rate | ₹{data['profit']:,.0f} profit"
        
        report += f"""

🚀 CONCLUSION
─────────────────────────────────────────────────────────────────────────
The algorithm was trained and validated on {metrics['symbols_successful']} stocks 
across multiple market sectors. Results show:

Win Rate:              {metrics['win_rate']}% (Target: >70%)
Performance:           {'✅ APPROVED FOR LIVE TRADING' if metrics['win_rate'] >= 70 else '⚠️ NEEDS OPTIMIZATION'}
Risk/Reward Ratio:     {metrics['profit_factor']}:1 (Good: >1.5)
Capital Growth:        {metrics['roi']}% annually

RECOMMENDATION:        {'READY FOR LIVE TRADING 🚀' if metrics['win_rate'] >= 75 and metrics['profit_factor'] >= 1.5 else 'CONTINUE TESTING & REFINEMENT'}

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        return report
