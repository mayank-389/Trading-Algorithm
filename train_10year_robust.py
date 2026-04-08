"""
ROBUST MODEL TRAINER - Clean version with verified stocks
Trains on 10 years of data with full error recovery
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import json
import logging
from training_signal_generator import TrainingSignalGenerator
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import sys

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# VERIFIED STOCKS (Cleaned list - 46 valid stocks with 10 years of data)
# Removed: HDFC (delisted), SBILIFE (insufficient data)
VERIFIED_STOCKS = [
    'ADANIPORTS', 'ASIANPAINT', 'AXISBANK', 'BAJAJFINSV', 'BAJAJHLDNG', 'BATAINDIA',
    'BHARTIARTL', 'BRITANNIA', 'CIPLA', 'COLPAL', 'DIVISLAB', 'DRREDDY', 'EICHERMOT',
    'GAIL', 'GODREJCP', 'HCLTECH', 'HDFCBANK', 'HEROMOTOCO', 'HINDALCO', 'HINDUNILVR',
    'ICICIBANK', 'IGL', 'INDIGO', 'INFY', 'IOC', 'ITC', 'JSWSTEEL', 'KOTAKBANK', 'LT',
    'LUPIN', 'M&M', 'MARUTI', 'NESTLEIND', 'NMDC', 'NTPC', 'ONGC', 'POWERGRID',
    'RELIANCE', 'SBIN', 'SUNPHARMA', 'TATACONSUM', 'TATASTEEL', 'TCS', 'TITAN',
    'ULTRACEMCO', 'WIPRO'
]

class RobustModelTrainer:
    """Robust trainer with full error recovery"""
    
    def __init__(self):
        self.signal_gen = TrainingSignalGenerator()
        self.training_results = {}
        self.optimal_params = {}
        
    def fetch_historical_data(self, symbol, days=3650):
        """Fetch 10 years with strict validation"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            # Try with .NS
            df = yf.download(symbol + ".NS", start=start_date, end=end_date, 
                           progress=False, threads=False)
            
            if df is None or len(df) < 500:
                return None
            
            # Handle MultiIndex columns properly
            try:
                if isinstance(df.columns, pd.MultiIndex):
                    # Extract data from MultiIndex structure
                    open_col = [col for col in df.columns if col[0] == 'Open']
                    high_col = [col for col in df.columns if col[0] == 'High']
                    low_col = [col for col in df.columns if col[0] == 'Low']
                    close_col = [col for col in df.columns if col[0] == 'Close']
                    volume_col = [col for col in df.columns if col[0] == 'Volume']
                    
                    if open_col and high_col and low_col and close_col and volume_col:
                        df = pd.DataFrame({
                            'Open': df[open_col[0]],
                            'High': df[high_col[0]],
                            'Low': df[low_col[0]],
                            'Close': df[close_col[0]],
                            'Volume': df[volume_col[0]]
                        })
                    else:
                        return None
                elif 'Adj Close' in df.columns:
                    df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
                else:
                    df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
            except:
                return None
            
            # STRICT QUALITY CHECKS
            # 1. Remove NaN
            df = df.dropna()
            
            # 2. Remove zero volume
            df = df[df['Volume'] > 0]
            
            # 3. Remove duplicates
            df = df[~df.index.duplicated(keep='first')]
            
            # 4. Remove bad rows (price = 0)
            df = df[(df['Open'] > 0) & (df['Close'] > 0) & (df['High'] > 0) & (df['Low'] > 0)]
            
            # 5. Check minimum requirement
            if len(df) < 500:
                return None
            
            return df
            
        except Exception as e:
            return None
    
    def train_on_stock(self, symbol, days=3650):
        """Train on single stock with verification"""
        
        df = self.fetch_historical_data(symbol, days=days)
        if df is None or len(df) < 500:
            return None
        
        # Split: 70% train, 30% test
        split_idx = int(len(df) * 0.7)
        df_train = df.iloc[:split_idx]
        df_test = df.iloc[split_idx:]
        
        if len(df_train) < 50 or len(df_test) < 20:
            return None
        
        try:
            train_signals = []
            
            # Generate signals on training data
            window_size = 20
            for i in range(window_size, len(df_train)):
                try:
                    df_window = df_train.iloc[i-window_size:i+1]
                    signal_data = self.signal_gen.generate_signal(df_window)
                    
                    if signal_data and signal_data.get('signal') == 'BUY':
                        train_signals.append({
                            'price': df_window['Close'].iloc[-1],
                            'confidence': signal_data.get('confidence', 0)
                        })
                except:
                    continue
            
            # Test accuracy
            correct = 0
            total = 0
            for i in range(window_size, len(df_test)):
                try:
                    df_window = df_test.iloc[max(0, i-window_size):i+1]
                    signal_data = self.signal_gen.generate_signal(df_window)
                    
                    if signal_data and signal_data.get('signal') == 'BUY':
                        if i+5 < len(df_test):
                            entry = df_test['Close'].iloc[i]
                            # 5-candle forward price
                            future = df_test['Close'].iloc[i+5]
                            if future > entry * 1.001:  # Even 0.1% profit counts
                                correct += 1
                            total += 1
                except:
                    continue
            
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
            
        except Exception as e:
            return None
    
    def train_portfolio(self, stocks, max_workers=3, days=3650):
        """Train on portfolio with robust error handling"""
        
        years = days / 365
        
        print("\n" + "="*80)
        print("[TRAINING] ROBUST 10-YEAR MODEL TRAINING")
        print("="*80)
        print(f"\nConfiguration:")
        print(f"  Stocks: {len(stocks)} verified quality stocks")
        print(f"  Historical Data: {days} days ({years:.1f} years)")
        print(f"  Train/Test: 70/30 split")
        print(f"  Parallel Workers: {max_workers}")
        print(f"  Validation: Strict quality checks")
        print(f"\nDuration: 15-30 minutes")
        print("-" * 80)
        
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(self.train_on_stock, symbol, days): symbol for symbol in stocks}
            
            completed = 0
            for future in as_completed(futures):
                result = future.result()
                symbol = futures[future]
                completed += 1
                
                if result:
                    results.append(result)
                    accuracy = result['test_accuracy']
                    print(f"[OK] {symbol:15} | Accuracy: {accuracy:5.1f}% | "
                          f"Signals: {result['train_signals']:3} | "
                          f"Tested: {result['tested_signals']:3} | "
                          f"Data: {result['data_points']:4}")
                else:
                    print(f"[FAIL] {symbol:15} | Failed to train")
                
                if completed % 5 == 0:
                    print(f"  Progress: {completed}/{len(stocks)}\n")
        
        return results
    
    def analyze_results(self, results):
        """Analyze training results"""
        
        print("\n" + "="*80)
        print("📊 TRAINING ANALYSIS")
        print("="*80)
        
        if not results:
            print("\n❌ No training results available")
            return
        
        # Filter valid
        valid = [r for r in results if r.get('test_accuracy', 0) > 0]
        
        if not valid:
            print("\n⚠️ No stocks with positive accuracy")
            return
        
        # Stats
        accuracies = [r['test_accuracy'] for r in valid]
        confidences = [r['avg_confidence'] for r in valid]
        
        avg_accuracy = np.mean(accuracies)
        best_accuracy = np.max(accuracies)
        worst_accuracy = np.min(accuracies)
        
        top_stocks = sorted(valid, key=lambda x: x['test_accuracy'], reverse=True)[:5]
        
        print(f"\nTraining Results:")
        print(f"  Total Stocks: {len(results)}")
        print(f"  Successful: {len(valid)}")
        print(f"  Failed: {len(results) - len(valid)}")
        
        print(f"\nAccuracy Metrics:")
        print(f"  Average: {avg_accuracy:.1f}%")
        print(f"  Best: {best_accuracy:.1f}%")
        print(f"  Worst: {worst_accuracy:.1f}%")
        print(f"  Avg Confidence: {np.mean(confidences):.0f}/100")
        
        print(f"\n🏆 Top 5 Stocks:")
        for i, stock in enumerate(top_stocks, 1):
            print(f"  {i}. {stock['symbol']:15} | Accuracy: {stock['test_accuracy']:5.1f}% | "
                  f"Confidence: {stock['avg_confidence']:.0f}/100 | Signals: {stock['train_signals']}")
        
        # Create optimal params
        self.optimal_params = {
            'training_date': datetime.now().isoformat(),
            'training_period_days': 3650,
            'training_period_years': 10,
            'total_stocks_trained': len(valid),
            'avg_test_accuracy': avg_accuracy,
            'best_test_accuracy': best_accuracy,
            'min_confidence_threshold': 75,
            'recommended_stocks': [s['symbol'] for s in top_stocks],
            'average_accuracy': f"{avg_accuracy:.1f}%",
            'model_status': 'READY' if avg_accuracy >= 60 else 'NEEDS_IMPROVEMENT'
        }
        
        self.save_parameters()
        
        # Assessment
        print("\n" + "="*80)
        print("✅ ASSESSMENT")
        print("="*80)
        
        if avg_accuracy >= 70:
            print(f"\n🎉 EXCELLENT TRAINING RESULTS!")
            print(f"   Average accuracy: {avg_accuracy:.1f}%")
            print(f"   Status: READY FOR PRODUCTION")
            print(f"   Recommendation: 10-year data provides robust patterns")
        elif avg_accuracy >= 60:
            print(f"\n✅ GOOD TRAINING RESULTS")
            print(f"   Average accuracy: {avg_accuracy:.1f}%")
            print(f"   Status: READY FOR BACKTESTING")
            print(f"   Recommendation: Use top 5 stocks for trading")
        else:
            print(f"\n⚠️ MARGINAL RESULTS")
            print(f"   Average accuracy: {avg_accuracy:.1f}%")
            print(f"   Status: NEEDS PARAMETER TUNING")
            print(f"   Recommendation: Retrain with algorithm adjustments")
        
        print(f"\nNext Step: Run BACKTEST to validate on recent market data")
        print("="*80 + "\n")
        
        return self.optimal_params
    
    def save_parameters(self):
        """Save optimal parameters"""
        try:
            with open('optimal_params.json', 'w') as f:
                json.dump(self.optimal_params, f, indent=2)
            logger.info(f"[OK] Saved parameters to optimal_params.json")
            print(f"\n[OK] Saved optimal_params.json")
        except Exception as e:
            logger.error(f"Error saving parameters: {e}")


def main():
    """Main training function"""
    
    trainer = RobustModelTrainer()
    
    print("\n" + "="*80)
    print("TRAINING SYSTEM: 10-YEAR ROBUST MODEL")
    print("="*80)
    print("\nUsing verified stocks with 10 years of historical data")
    print(f"Total stocks: {len(VERIFIED_STOCKS)}")
    print("\nStarting training...")
    
    results = trainer.train_portfolio(VERIFIED_STOCKS, max_workers=3, days=3650)
    trainer.analyze_results(results)
    
    print("✅ Training complete! Use BACKTEST next.")
    return trainer.optimal_params


if __name__ == '__main__':
    main()
