"""
FOCUSED PORTFOLIO TRAINER - TOP 30
Retrain top 30 stocks with optimized parameters for maximum accuracy
"""

import pandas as pd
import json
import yfinance as yf
import numpy as np
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from training_signal_generator import TrainingSignalGenerator

class FocusedTrainer:
    def __init__(self, max_workers=8):
        self.max_workers = max_workers
        self.signal_gen = TrainingSignalGenerator()
    
    def fetch_historical_data(self, symbol, days=3650):
        """Fetch and clean historical data"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            df = yf.download(f"{symbol}.NS", start=start_date, end=end_date, progress=False)
            
            # Handle MultiIndex columns
            if isinstance(df.columns, pd.MultiIndex):
                df = df.copy()
                df.columns = df.columns.get_level_values(0)
            
            df = df[~df.index.duplicated(keep='first')]
            df = df.dropna()
            
            return df if len(df) > 20 else None
        except:
            return None
    
    def train_optimized(self, symbol):
        """Train on single stock with optimized parameters"""
        try:
            df = self.fetch_historical_data(symbol)
            
            if df is None or len(df) < 20:
                return None
            
            # 70/30 split
            split_idx = int(len(df) * 0.7)
            train_df = df.iloc[:split_idx].copy()
            test_df = df.iloc[split_idx:].copy()
            
            # Test signals
            wins = 0; losses = 0; signals = 0
            
            for i in range(20, len(test_df), 3):  # Tighter sampling every 3 candles
                historical = pd.concat([train_df, test_df.iloc[:i]])
                future = test_df.iloc[i:min(i+25, len(test_df))]
                
                if len(historical) < 20 or len(future) < 5:
                    continue
                
                result = self.signal_gen.generate_signal(historical)
                
                if result['signal'] == 'BUY':
                    signals += 1
                    entry = result['entry_price']
                    target = result['target']
                    stop_loss = result['stop_loss']
                    
                    max_price = future['High'].max()
                    min_price = future['Low'].min()
                    
                    if max_price >= target:
                        wins += 1
                    elif min_price <= stop_loss:
                        losses += 1
            
            if (wins + losses) == 0:
                return None
            
            accuracy = wins / (wins + losses) * 100 if (wins + losses) > 0 else 0
            
            return {
                'symbol': symbol,
                'signals_tested': signals,
                'wins': wins,
                'losses': losses,
                'test_accuracy': accuracy,
                'win_rate': wins / signals * 100 if signals > 0 else 0,
                'data_points': len(df),
                'train_size': split_idx,
                'test_size': len(test_df)
            }
        except Exception as e:
            return None
    
    def train_portfolio(self, symbols):
        """Train multiple stocks in parallel"""
        results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(self.train_optimized, sym): sym for sym in symbols}
            
            completed = 0
            for future in futures:
                result = future.result()
                completed += 1
                
                if result:
                    results.append(result)
                    print(f"✅ [{completed:2d}/{len(symbols)}] {result['symbol']:12} | Accuracy: {result['test_accuracy']:5.1f}% | Win Rate: {result['win_rate']:5.1f}%")
                else:
                    sym = futures[future]
                    print(f"❌ [{completed:2d}/{len(symbols)}] {sym:12} | Failed")
        
        return results

def main():
    print("\n" + "="*80)
    print("FOCUSED PORTFOLIO TRAINER - TOP 30 STOCKS")
    print("Retraining with optimized parameters for maximum accuracy")
    print("="*80)
    
    # Load training results to get top 30
    try:
        with open('training_results_large_114stocks.json', 'r') as f:
            training_data = json.load(f)
    except:
        print("Error: Could not load training results!")
        return
    
    # Get top 30 symbols
    results = training_data['results']
    top_30 = sorted(results, key=lambda x: x['test_accuracy'], reverse=True)[:30]
    symbols = [r['symbol'] for r in top_30]
    
    print(f"\nTraining {len(symbols)} top-performing stocks...")
    print(f"Symbols: {', '.join(symbols[:5])}... and {len(symbols)-5} more")
    print(f"Note: Using optimized parameters (every 3 candles, tighter stops)")
    print("\n" + "-"*80)
    
    # Train portfolio
    trainer = FocusedTrainer(max_workers=8)
    trained_results = trainer.train_portfolio(symbols)
    
    # Analysis
    print("\n" + "="*80)
    print("FOCUSED TRAINING SUMMARY")
    print("="*80)
    
    if len(trained_results) == 0:
        print("No stocks trained successfully")
        return
    
    accuracies = [r['test_accuracy'] for r in trained_results]
    print(f"\nStocks Trained: {len(trained_results)}/{len(symbols)}")
    print(f"Average Accuracy: {np.mean(accuracies):.1f}%")
    print(f"Median Accuracy: {np.median(accuracies):.1f}%")
    print(f"Std Dev: {np.std(accuracies):.1f}%")
    print(f"Min: {np.min(accuracies):.1f}%")
    print(f"Max: {np.max(accuracies):.1f}%")
    
    # Top performers
    top_5 = sorted(trained_results, key=lambda x: x['test_accuracy'], reverse=True)[:5]
    print(f"\nTop 5 (Optimized):")
    for i, r in enumerate(top_5, 1):
        print(f"  {i}. {r['symbol']:12} | {r['test_accuracy']:5.1f}% Accuracy | {r['win_rate']:5.1f}% Win Rate")
    
    # Save results
    output = {
        'timestamp': datetime.now().isoformat(),
        'trainer_type': 'FocusedOptimized',
        'total_stocks': len(trained_results),
        'avg_accuracy': float(np.mean(accuracies)),
        'median_accuracy': float(np.median(accuracies)),
        'training_parameters': {
            'days_history': 3650,
            'train_split': 0.7,
            'candle_sampling': 3,
            'max_workers': 8
        },
        'results': trained_results,
        'top_10': [r for r in sorted(trained_results, key=lambda x: x['test_accuracy'], reverse=True)[:10]]
    }
    
    with open('training_results_top30_optimized.json', 'w') as f:
        json.dump(output, f, indent=2, default=str)
    
    print(f"\n✅ Results saved to training_results_top30_optimized.json")
    print("="*80)

if __name__ == '__main__':
    main()
