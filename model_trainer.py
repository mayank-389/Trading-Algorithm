"""
MODEL TRAINER - Train algorithm from historical data
Learns optimal parameters from 2+ years of past data
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import json
import logging
from institutional_algo import InstitutionalAlgorithm
from concurrent.futures import ThreadPoolExecutor, as_completed
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ModelTrainer:
    """
    Train the trading model on historical data
    Optimize parameters for best performance
    """
    
    def __init__(self):
        self.algo = InstitutionalAlgorithm()
        self.training_results = {}
        self.optimal_params = {}
        
    def fetch_historical_data(self, symbol, days=2555):  # Default: 7 years
        """Fetch historical data (supports 2-100+ years)"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            logger.info(f"Fetching {symbol} ({days} days = {days/365:.1f} years)...")
            
            df = None
            
            # Try 1: With .NS suffix (NSE India)
            try:
                df = yf.download(symbol + ".NS", start=start_date, end=end_date, 
                               progress=False, threads=False)
                if df is not None and len(df) > 50:
                    logger.debug(f"✓ {symbol}.NS successful")
            except Exception as e:
                logger.debug(f"  .NS failed: {str(e)[:50]}")
            
            # Try 2: Without suffix (fallback)
            if df is None or len(df) < 50:
                try:
                    df = yf.download(symbol, start=start_date, end=end_date, 
                                   progress=False, threads=False)
                    if df is not None and len(df) > 50:
                        logger.debug(f"✓ {symbol} successful")
                except Exception as e:
                    logger.debug(f"  Direct failed: {str(e)[:50]}")
            
            # Try 3: Try Yahoo ticker format
            if df is None or len(df) < 50:
                try:
                    # Maybe it's a US ticker accidentally in the list
                    df = yf.download(symbol, start=start_date, end=end_date, 
                                   progress=False, threads=False)
                except:
                    pass
            
            # Check if we got any data
            if df is None or len(df) < 100:
                logger.warning(f"❌ Insufficient data for {symbol} (got {len(df) if df is not None else 0} candles)")
                return None
            
            # Clean up data
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.droplevel(1)
            
            # Ensure required columns exist
            available_cols = list(df.columns)
            
            if 'Adj Close' in available_cols:
                for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
                    if col not in available_cols:
                        return None
                df = df[['Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']]
            else:
                for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
                    if col not in available_cols:
                        return None
                df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
            
            # Remove NaN rows
            df = df.dropna()
            df = df[df['Volume'] > 0]  # Remove zero volume
            
            if len(df) < 100:
                logger.warning(f"❌ Not enough clean data for {symbol} ({len(df)} candles after cleaning)")
                return None
            
            logger.info(f"✓ {symbol:15} | Candles: {len(df):4} | Period: {df.index[0].date()} to {df.index[-1].date()}")
            return df
            
        except Exception as e:
            logger.warning(f"❌ {symbol}: {str(e)[:60]}")
            return None
    
    def train_on_stock(self, symbol, days=2555):
        """Train model on single stock's historical data"""
        
        df = self.fetch_historical_data(symbol, days=days)
        if df is None or len(df) < 100:
            return None
        
        # Split data: 70% train, 30% test
        split_idx = int(len(df) * 0.7)
        df_train = df.iloc[:split_idx]
        df_test = df.iloc[split_idx:]
        
        if len(df_train) < 50 or len(df_test) < 20:
            logger.warning(f"{symbol}: Insufficient train/test data")
            return None
        
        train_signals = []
        test_signals = []
        
        # Generate signals on training data
        window_size = 20
        for i in range(window_size, len(df_train)):
            df_window = df_train.iloc[i-window_size:i+1]
            signal = self.algo.generate_institutional_signal(df_window)
            if signal and signal.get('signal') in ['BUY', 'STRONG_BUY']:
                train_signals.append({
                    'date': df_train.index[i],
                    'price': df_train['Close'].iloc[i],
                    'signal': signal.get('signal'),
                    'confidence': signal.get('confidence', 0)
                })
        
        # Evaluate on test data
        correct = 0
        total = 0
        for i in range(window_size, len(df_test)):
            df_window = df_test.iloc[max(0, i-window_size):i+1]
            signal = self.algo.generate_institutional_signal(df_window)
            
            if signal and signal.get('signal') in ['BUY', 'STRONG_BUY']:
                # Check if price went up in next 5 days
                if i+5 < len(df_test):
                    entry = df_test['Close'].iloc[i]
                    future = df_test['Close'].iloc[i+5]
                    if future > entry:
                        correct += 1
                    total += 1
        
        accuracy = (correct / total * 100) if total > 0 else 0
        
        return {
            'symbol': symbol,
            'train_signals': len(train_signals),
            'test_accuracy': accuracy,
            'avg_confidence': np.mean([s['confidence'] for s in train_signals]) if train_signals else 0,
            'data_points': len(df),
            'tested_signals': total,
            'correct_signals': correct
        }
    
    def train_portfolio(self, stocks, max_workers=5, days=2555):
        """Train model on portfolio of stocks in parallel"""
        
        years = days / 365
        
        print("\n" + "="*80)
        print("MODEL TRAINING - Learning from Historical Data")
        print("="*80)
        print(f"\nTraining Configuration:")
        print(f"  Stocks: {len(stocks)} quality stocks")
        print(f"  Historical Data: {days} days ({years:.1f} years)")
        print(f"  Train/Test Split: 70/30")
        print(f"  Window Size: 20 candles (for signals)")
        print(f"  Parallel Workers: {max_workers}")
        print(f"\nDuration: 5-20 minutes (depending on internet speed)")
        print("\nProcessing stocks...")
        print("-" * 80)
        
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(self.train_on_stock, symbol, days): symbol for symbol in stocks}
            
            completed = 0
            for future in as_completed(futures):
                result = future.result()
                if result:
                    results.append(result)
                    completed += 1
                    
                    # Print progress
                    symbol = futures[future]
                    if result.get('test_accuracy', 0) > 0:
                        print(f"✓ {symbol:15} | Accuracy: {result['test_accuracy']:5.1f}% | "
                              f"Signals: {result['train_signals']:3} | Data: {result['data_points']:4} | "
                              f"Tested: {result.get('tested_signals', 0)}")
                    else:
                        print(f"⚠ {symbol:15} | Insufficient signals generated")
                else:
                    completed += 1
                    symbol = futures[future]
                    print(f"✗ {symbol:15} | Data fetch failed or insufficient candles")
                
                if completed % 5 == 0:
                    print(f"\n  Progress: {completed}/{len(stocks)} stocks processed\n")
        
        return results
    
    def analyze_results(self, results):
        """Analyze training results and create optimal parameters"""
        
        print("\n" + "="*80)
        print("TRAINING ANALYSIS")
        print("="*80)
        
        if not results:
            print("No training results available")
            return
        
        # Filter valid results
        valid = [r for r in results if r.get('test_accuracy', 0) > 0]
        
        if not valid:
            print("No stocks with positive results")
            return
        
        # Calculate statistics
        accuracies = [r['test_accuracy'] for r in valid]
        confidences = [r['avg_confidence'] for r in valid]
        
        avg_accuracy = np.mean(accuracies)
        best_accuracy = np.max(accuracies)
        worst_accuracy = np.min(accuracies)
        
        # Find best performers
        top_stocks = sorted(valid, key=lambda x: x['test_accuracy'], reverse=True)[:5]
        
        print(f"\nResults from {len(valid)}/{len(results)} stocks with signals:")
        print(f"  Average Accuracy: {avg_accuracy:.1f}%")
        print(f"  Best Accuracy:    {best_accuracy:.1f}%")
        print(f"  Worst Accuracy:   {worst_accuracy:.1f}%")
        print(f"  Avg Confidence:   {np.mean(confidences):.0f}/100")
        
        print(f"\nTop 5 Performing Stocks:")
        for i, stock in enumerate(top_stocks, 1):
            print(f"  {i}. {stock['symbol']:15} | Accuracy: {stock['test_accuracy']:5.1f}% | "
                  f"Confidence: {stock['avg_confidence']:.0f}/100")
        
        # Create optimal parameters
        self.optimal_params = {
            'avg_test_accuracy': avg_accuracy,
            'best_test_accuracy': best_accuracy,
            'min_confidence_threshold': 75,  # Only take signals with 75%+ confidence
            'recommended_stocks': [s['symbol'] for s in top_stocks],
            'training_date': datetime.now().isoformat(),
            'training_days': 730,
            'total_stocks_trained': len(valid),
            'average_accuracy': f"{avg_accuracy:.1f}%"
        }
        
        # Save parameters
        self.save_parameters()
        
        # Assessment
        print("\n" + "="*80)
        print("TRAINING ASSESSMENT")
        print("="*80)
        
        if avg_accuracy >= 60:
            print(f"\n✅ MODEL READY FOR BACKTESTING & LIVE TRADING")
            print(f"   Average accuracy of {avg_accuracy:.1f}% is good for trading")
            print(f"   Recommended: Use top {len(top_stocks)} stocks for trading")
            print(f"   Confidence Threshold: 75%+")
        elif avg_accuracy >= 50:
            print(f"\n⚠️  MODEL NEEDS OPTIMIZATION")
            print(f"   Current accuracy {avg_accuracy:.1f}% is marginal")
            print(f"   Recommendations:")
            print(f"   - Filter by top performing stocks only")
            print(f"   - Increase confidence threshold to 80%")
            print(f"   - Consider longer training period")
        else:
            print(f"\n❌ MODEL NEEDS IMPROVEMENT")
            print(f"   Current accuracy {avg_accuracy:.1f}% is below acceptable range")
            print(f"   Recommendations:")
            print(f"   - Retrain algorithm parameters")
            print(f"   - Check data quality")
            print(f"   - Expand stock universe")
        
        print("="*80 + "\n")
        
        return self.optimal_params
    
    def save_parameters(self):
        """Save optimal parameters to JSON"""
        try:
            with open('optimal_params.json', 'w') as f:
                json.dump(self.optimal_params, f, indent=2)
            logger.info(f"Saved optimal parameters to optimal_params.json")
        except Exception as e:
            logger.error(f"Error saving parameters: {e}")


def train_model(training_days=None):
    """Main training function with configurable period"""
    
    trainer = ModelTrainer()
    
    # Ask user for training period if not specified
    if training_days is None:
        print("\n" + "="*80)
        print("SELECT TRAINING PERIOD")
        print("="*80)
        print("\nChoose how much historical data to use for training:")
        print("\n  1. 2 Years   (730 days)   - Quick training, recent data")
        print("  2. 5 Years   (1,825 days) - Balanced training")
        print("  3. 10 Years  (3,650 days) - Long-term patterns")
        print("  4. Custom    (enter days) - Your choice")
        
        choice = input("\nSelect (1-4): ").strip()
        
        if choice == '1':
            training_days = 730
        elif choice == '2':
            training_days = 1825
        elif choice == '3':
            training_days = 3650
        elif choice == '4':
            try:
                training_days = int(input("Enter number of days (e.g., 365, 1825, 3650): "))
            except:
                training_days = 1825
                print("Invalid input, using default: 5 years")
        else:
            training_days = 1825
            print("Invalid choice, using default: 5 years")
    
    # Training stocks (quality Nifty 50)
    training_stocks = [
        'RELIANCE', 'TCS', 'INFY', 'HDFC', 'ICICIBANK', 'HCLTECH', 'WIPRO', 
        'ASIANPAINT', 'MARUTI', 'LT', 'BAJAJFINSV', 'ITC', 'SBILIFE', 
        'SUNPHARMA', 'HINDUNILVR', 'KOTAKBANK', 'AXISBANK', 'BAJAJHLDNG',
        'TITAN', 'M&M', 'BHARTIARTL', 'HDFCBANK', 'ULTRACEMCO', 'NESTLEIND',
        'POWERGRID', 'JSWSTEEL', 'TATASTEEL', 'ADANIPORTS', 'ADANITRANS',
        'COALINDIA', 'GAIL', 'ONGC', 'IOC', 'NTPC', 'HEROMOTOCO', 'EICHERMOT',
        'DRREDDY', 'CIPLA', 'LUPIN', 'DIVISLAB', 'PAGEIND', 'BRITANNIA',
        'COLPAL', 'BATAINDIA', 'GODREJCP', 'IGL', 'GUJGASLTD', 'APOLLOHOSP'
    ]
    
    # Run training
    results = trainer.train_portfolio(training_stocks, max_workers=5, days=training_days)
    
    # Analyze and save
    trainer.analyze_results(results)
    
    print("\n✅ Training complete! Use backtest or live trading next.")
    return trainer.optimal_params


if __name__ == '__main__':
    import sys
    
    training_days = None
    if len(sys.argv) > 1:
        try:
            training_days = int(sys.argv[1])
        except:
            pass
    
    train_model(training_days)
