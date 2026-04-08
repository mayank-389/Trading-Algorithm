"""
RECENT DATA BACKTEST - 2026
Validate trained models on current/recent market data (2026)
"""

import pandas as pd
import json
import yfinance as yf
import numpy as np
from datetime import datetime, timedelta
from training_signal_generator import TrainingSignalGenerator

def fetch_recent_data(symbol, days=180):
    """Fetch recent data for backtest"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        df = yf.download(f"{symbol}.NS", start=start_date, end=end_date, progress=False)
        
        # Handle MultiIndex columns from yfinance
        if isinstance(df.columns, pd.MultiIndex):
            df = df.copy()
            df.columns = df.columns.get_level_values(0)
        
        # Remove duplicates and clean
        df = df[~df.index.duplicated(keep='first')]
        df = df.dropna()
        
        return df if len(df) > 50 else None
    except:
        return None

def test_signals_on_recent(symbol, df, generators=None):
    """Test signals on recent data"""
    if df is None or len(df) < 50:
        return None
    
    signal_gen = TrainingSignalGenerator()
    
    signals = []; wins = 0; losses = 0
    
    for i in range(50, len(df), 5):  # Sample every 5 candles
        historical_df = df.iloc[:i].copy()
        future_df = df.iloc[i:min(i+20, len(df))].copy()
        
        if len(historical_df) < 20 or len(future_df) < 5:
            continue
        
        result = signal_gen.generate_signal(historical_df)
        
        if result['signal'] == 'BUY':
            entry = result['entry_price']
            target = result['target']
            stop_loss = result['stop_loss']
            
            # Check future price movement
            max_price = future_df['High'].max()
            min_price = future_df['Low'].min()
            
            if max_price >= target:
                wins += 1
            elif min_price <= stop_loss:
                losses += 1
            
            signals.append({
                'date': df.index[i],
                'entry': entry,
                'target': target,
                'stop_loss': stop_loss,
                'hit_target': max_price >= target,
                'hit_stop': min_price <= stop_loss
            })
    
    if len(signals) == 0:
        return None
    
    accuracy = wins / (wins + losses) * 100 if (wins + losses) > 0 else 0
    
    return {
        'symbol': symbol,
        'signals_tested': len(signals),
        'wins': wins,
        'losses': losses,
        'accuracy': accuracy,
        'recent_signals': signals[-5:]  # Last 5 signals
    }

def main():
    print("\n" + "="*80)
    print("RECENT DATA BACKTEST - 2026")
    print("Validating models on current market data (Last 6 months)")
    print("="*80)
    
    # Load training results
    try:
        with open('training_results_large_114stocks.json', 'r') as f:
            training_data = json.load(f)
    except:
        print("Error: Could not load training results!")
        return
    
    # Get top 40 performers
    results = training_data['results']
    top_40 = sorted(results, key=lambda x: x['test_accuracy'], reverse=True)[:40]
    
    print(f"\nTesting {len(top_40)} top-performing stocks on recent data...")
    print("\n" + "-"*80)
    
    backtest_results = []
    
    for idx, stock_result in enumerate(top_40):
        symbol = stock_result['symbol']
        trained_accuracy = stock_result['test_accuracy']
        
        # Fetch recent data
        df = fetch_recent_data(symbol, days=180)
        
        if df is None:
            print(f"[{idx+1:2d}] {symbol:12} | Failed to fetch recent data")
            continue
        
        # Test signals
        test_result = test_signals_on_recent(symbol, df)
        
        if test_result is None:
            print(f"[{idx+1:2d}] {symbol:12} | No signals generated")
            continue
        
        backtest_results.append(test_result)
        
        # Print result
        accuracy_diff = test_result['accuracy'] - trained_accuracy
        diff_sign = "+" if accuracy_diff > 0 else ""
        
        status = "✅" if test_result['accuracy'] > trained_accuracy else "⚠️"
        
        print(f"[{idx+1:2d}] {symbol:12} | Train: {trained_accuracy:5.1f}% | Recent: {test_result['accuracy']:5.1f}% ({diff_sign}{accuracy_diff:5.1f}%) | {test_result['signals_tested']:2d} signals | {status}")
    
    # Summary
    print("\n" + "="*80)
    print("RECENT BACKTEST SUMMARY")
    print("="*80)
    
    if len(backtest_results) == 0:
        print("No stocks could be tested")
        return
    
    accuracies = [r['accuracy'] for r in backtest_results]
    avg_accuracy = np.mean(accuracies)
    median_accuracy = np.median(accuracies)
    
    print(f"\nStocks Tested: {len(backtest_results)}/{len(top_40)}")
    print(f"Average Accuracy: {avg_accuracy:.1f}%")
    print(f"Median Accuracy: {median_accuracy:.1f}%")
    print(f"Std Dev: {np.std(accuracies):.1f}%")
    
    # Top performers
    top_recent = sorted(backtest_results, key=lambda x: x['accuracy'], reverse=True)[:5]
    print(f"\nTop 5 Recent Performers:")
    for i, r in enumerate(top_recent, 1):
        print(f"  {i}. {r['symbol']:12} | {r['accuracy']:5.1f}% ({r['wins']}/{r['wins']+r['losses']} wins)")
    
    # Save results
    output = {
        'timestamp': datetime.now().isoformat(),
        'tested_stocks': len(backtest_results),
        'avg_accuracy': avg_accuracy,
        'backtest_period_days': 180,
        'top_5': [{'symbol': r['symbol'], 'accuracy': r['accuracy']} for r in top_recent],
        'all_results': backtest_results
    }
    
    with open('backtest_recent_2026_results.json', 'w') as f:
        json.dump(output, f, indent=2, default=str)
    
    print(f"\n✅ Results saved to backtest_recent_2026_results.json")
    print("="*80)

if __name__ == '__main__':
    main()
