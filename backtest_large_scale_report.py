"""
LARGE-SCALE BACKTEST
Backtest trained models from 114 stocks across 10 years
"""

import pandas as pd
import json
import numpy as np
from datetime import datetime
from training_signal_generator import TrainingSignalGenerator

def load_training_results():
    """Load training results from file"""
    try:
        with open('training_results_large_114stocks.json', 'r') as f:
            return json.load(f)
    except:
        return None

def main():
    print("\n" + "="*80)
    print("LARGE-SCALE BACKTEST REPORT")
    print("="*80)
    
    # Load results
    results = load_training_results()
    
    if not results:
        print("Error: Could not load training results!")
        return
    
    results_data = results.get('results', [])
    
    print(f"\nTraining Summary:")
    print(f"  Stocks Trained: {results['total_stocks']}")
    print(f"  Average Accuracy: {results['avg_accuracy']:.1f}%")
    print(f"  Timestamp: {results['timestamp']}")
    
    # Calculate portfolio statistics
    accuracies = [r['test_accuracy'] for r in results_data]
    total_signals = sum(r['tested_signals'] for r in results_data)
    total_wins = sum(r['test_wins'] for r in results_data)
    total_losses = sum(r['test_losses'] for r in results_data)
    
    overall_accuracy = (total_wins / (total_wins + total_losses) * 100) if (total_wins + total_losses) > 0 else 0
    
    print(f"\nPortfolio Performance:")
    print(f"  Total Signals: {total_signals:,}")
    print(f"  Total Wins: {total_wins:,}")
    print(f"  Total Losses: {total_losses:,}")
    print(f"  Portfolio Accuracy: {overall_accuracy:.1f}%")
    print(f"  Win Rate: {total_wins / total_signals * 100:.1f}%")
    print(f"  Loss Rate: {total_losses / total_signals * 100:.1f}%")
    
    # Per-stock analysis
    print(f"\nBy Sector/Category:")
    
    # Group by accuracy ranges
    excellent = [r for r in results_data if r['test_accuracy'] >= 60]
    good = [r for r in results_data if 50 <= r['test_accuracy'] < 60]
    okay = [r for r in results_data if 40 <= r['test_accuracy'] < 50]
    poor = [r for r in results_data if r['test_accuracy'] < 40]
    
    print(f"  Excellent (60%+): {len(excellent)} stocks")
    for r in excellent[:5]:
        print(f"    - {r['symbol']:12} | {r['test_accuracy']:5.1f}%")
    if len(excellent) > 5:
        print(f"    ... and {len(excellent)-5} more")
    
    print(f"  Good (50-60%): {len(good)} stocks")
    print(f"  Okay (40-50%): {len(okay)} stocks")
    print(f"  Needs Work (<40%): {len(poor)} stocks")
    
    # Risk analysis
    print(f"\nRisk Analysis:")
    print(f"  Std Dev of Accuracy: {np.std(accuracies):.1f}%")
    print(f"  Min Accuracy: {np.min(accuracies):.1f}%")
    print(f"  Max Accuracy: {np.max(accuracies):.1f}%")
    print(f"  Median Accuracy: {np.median(accuracies):.1f}%")
    
    # Recommendations
    print(f"\n" + "="*80)
    print("RECOMMENDATIONS")
    print("="*80)
    
    if overall_accuracy > 50:
        print(f"\n[OK] Portfolio shows promise with {overall_accuracy:.1f}% overall accuracy")
        print(f"  - Ready for live backtesting on recent data")
        print(f"  - Consider deploying on {len(excellent)} top-performing stocks")
    else:
        print(f"\n[CAUTION] Portfolio needs improvement ({overall_accuracy:.1f}% accuracy)")
        print(f"  - Focus training on top {len(excellent)} performers")
        print(f"  - Review signal generation rules")
    
    print(f"\nNext Steps:")
    print(f"  1. Run backtest_recent_data.py for validation on recent market data")
    print(f"  2. Deploy on top {len(excellent)} stocks for live trading")
    print(f"  3. Monitor performance and retrain monthly")
    
    print("\n" + "="*80)

if __name__ == '__main__':
    main()
