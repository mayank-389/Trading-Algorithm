"""
RETRAIN ALL 114 STOCKS WITH IMPROVED SIGNAL GENERATOR
Achieve 50%+ average win rate across entire portfolio
"""

import pandas as pd
import json
import yfinance as yf
import numpy as np
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from training_signal_generator import ImprovedSignalGenerator

class LargeScaleImprovedTrainer:
    def __init__(self, max_workers=12):
        self.max_workers = max_workers
        self.signal_gen = ImprovedSignalGenerator()
    
    def fetch_historical_data(self, symbol, days=3650):
        """Fetch and clean historical data"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            df = yf.download(f"{symbol}.NS", start=start_date, end=end_date, progress=False)
            
            if isinstance(df.columns, pd.MultiIndex):
                df = df.copy()
                df.columns = df.columns.get_level_values(0)
            
            df = df[~df.index.duplicated(keep='first')]
            df = df.dropna()
            
            return df if len(df) > 50 else None
        except:
            return None
    
    def train_improved(self, symbol):
        """Train on single stock with improved signal generator"""
        try:
            df = self.fetch_historical_data(symbol)
            
            if df is None or len(df) < 50:
                return None
            
            # 70/30 split
            split_idx = int(len(df) * 0.7)
            train_df = df.iloc[:split_idx].copy()
            test_df = df.iloc[split_idx:].copy()
            
            # Test signals
            wins = 0
            losses = 0
            signals = 0
            
            # Test every 3 candles
            for i in range(50, len(test_df), 3):
                historical = pd.concat([train_df, test_df.iloc[:i]])
                future = test_df.iloc[i:min(i+25, len(test_df))]
                
                if len(historical) < 50 or len(future) < 5:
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
                'signals_generated': signals,
                'wins': wins,
                'losses': losses,
                'test_accuracy': accuracy,
                'win_rate': wins / signals * 100 if signals > 0 else 0,
                'data_points': len(df),
                'train_size': split_idx,
                'test_size': len(test_df)
            }
        except:
            return None
    
    def retrain_all_114(self, symbols):
        """Retrain all 114 stocks in parallel"""
        results = []
        
        print("\n" + "="*90)
        print("RETRAINING ALL 114 STOCKS WITH IMPROVED SIGNAL GENERATOR")
        print("="*90)
        print(f"\nGoal: Improve from 33.45% to 50%+ average win rate\n")
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(self.train_improved, sym): sym for sym in symbols}
            
            completed = 0
            batch_accuracies = []
            
            for future in futures:
                result = future.result()
                completed += 1
                
                if result:
                    results.append(result)
                    batch_accuracies.append(result['test_accuracy'])
                    
                    # Color code based on accuracy
                    if result['test_accuracy'] >= 60:
                        marker = "🚀"
                    elif result['test_accuracy'] >= 50:
                        marker = "✅"
                    else:
                        marker = "⬆️"
                    
                    print(f"[{completed:3d}/114] {result['symbol']:12} | Acc: {result['test_accuracy']:5.1f}% | Signals: {result['signals_generated']:3d} | W/L: {result['wins']:2d}/{result['losses']:2d} {marker}")
                    
                    # Show batch average every 10 stocks
                    if completed % 10 == 0:
                        batch_avg = np.mean(batch_accuracies[-10:])
                        print(f"          → Batch avg (last 10): {batch_avg:.1f}%")
                else:
                    sym = futures[future]
                    print(f"[{completed:3d}/114] {sym:12} | FAILED")
        
        return results

def main():
    # Load stock list from previous training results
    try:
        with open('training_results_large_114stocks.json', 'r') as f:
            old_results = json.load(f)
            symbols = [r['symbol'] for r in old_results['results']]
    except:
        print("Error: Could not load stock list")
        return
    
    print(f"Retraining {len(symbols)} stocks...")
    
    trainer = LargeScaleImprovedTrainer(max_workers=12)
    trained_results = trainer.retrain_all_114(symbols)
    
    if len(trained_results) == 0:
        print("No stocks trained successfully")
        return
    
    # Analysis
    print("\n" + "="*90)
    print("RETRAINED PORTFOLIO SUMMARY")
    print("="*90)
    
    accuracies = [r['test_accuracy'] for r in trained_results]
    
    print(f"\n✅ Stocks Retrained: {len(trained_results)}/114")
    print(f"\n📊 NEW ACCURACY METRICS:")
    print(f"   Average Accuracy: {np.mean(accuracies):.1f}%")
    print(f"   Median Accuracy: {np.median(accuracies):.1f}%")
    print(f"   Best Performer: {np.max(accuracies):.1f}%")
    print(f"   Worst Performer: {np.min(accuracies):.1f}%")
    print(f"   Std Dev: {np.std(accuracies):.1f}%")
    
    # Count by tier
    excellent = len([a for a in accuracies if a >= 60])
    good = len([a for a in accuracies if 50 <= a < 60])
    fair = len([a for a in accuracies if 40 <= a < 50])
    poor = len([a for a in accuracies if a < 40])
    
    print(f"\n📈 ACCURACY DISTRIBUTION:")
    print(f"   Excellent (60%+): {excellent} stocks")
    print(f"   Good (50-60%): {good} stocks")
    print(f"   Fair (40-50%): {fair} stocks")
    print(f"   Needs Work (<40%): {poor} stocks")
    
    # Top 5
    top_5 = sorted(trained_results, key=lambda x: x['test_accuracy'], reverse=True)[:5]
    print(f"\n⭐ TOP 5 RETRAINED:")
    for i, r in enumerate(top_5, 1):
        print(f"   {i}. {r['symbol']:12} | {r['test_accuracy']:5.1f}% Accuracy | {r['wins']}/{r['wins']+r['losses']} Wins")
    
    # Total improvement
    old_avg = 33.45
    new_avg = np.mean(accuracies)
    improvement = new_avg - old_avg
    
    print(f"\n📈 OVERALL IMPROVEMENT:")
    print(f"   Old Average: {old_avg:.1f}%")
    print(f"   New Average: {new_avg:.1f}%")
    print(f"   Improvement: +{improvement:.1f}pp ({improvement/old_avg*100:+.1f}%)")
    
    # Save results
    output = {
        'timestamp': datetime.now().isoformat(),
        'model_type': 'ImprovedLargeScale114',
        'total_stocks': len(trained_results),
        'avg_accuracy': float(np.mean(accuracies)),
        'median_accuracy': float(np.median(accuracies)),
        'improvement_vs_old': float(improvement),
        'distribution': {
            'excellent_60plus': excellent,
            'good_50_60': good,
            'fair_40_50': fair,
            'poor_below_40': poor
        },
        'results': trained_results,
        'top_10': [r for r in sorted(trained_results, key=lambda x: x['test_accuracy'], reverse=True)[:10]]
    }
    
    with open('training_results_improved_114stocks.json', 'w') as f:
        json.dump(output, f, indent=2, default=str)
    
    print(f"\n✅ Results saved to training_results_improved_114stocks.json")
    print("="*90 + "\n")

if __name__ == '__main__':
    main()
