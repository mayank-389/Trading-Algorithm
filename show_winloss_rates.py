"""
WIN & LOSS RATE ANALYSIS
"""

import json

# Load large scale training results
with open('training_results_large_114stocks.json', 'r') as f:
    data = json.load(f)

results = data['results']

print('\n' + '='*90)
print('WIN & LOSS RATE ANALYSIS - 114 STOCKS (10-Year Training Data)')
print('='*90)

# Calculate overall stats
total_wins = sum(r.get('test_wins', 0) for r in results)
total_losses = sum(r.get('test_losses', 0) for r in results)
total_signals = sum(r.get('tested_signals', 0) for r in results)

print(f'\n📊 PORTFOLIO STATISTICS:')
print(f'  Total Signals Tested: {total_signals:,}')
print(f'  Total Winning Trades: {total_wins:,}')
print(f'  Total Losing Trades: {total_losses:,}')
print(f'  Total Completed Trades: {total_wins + total_losses:,}')

overall_win_rate = (total_wins / (total_wins + total_losses) * 100) if (total_wins + total_losses) > 0 else 0
overall_loss_rate = (total_losses / (total_wins + total_losses) * 100) if (total_wins + total_losses) > 0 else 0

print(f'\n🎯 OVERALL PERFORMANCE:')
print(f'  ✅ Win Rate: {overall_win_rate:.2f}%')
print(f'  ❌ Loss Rate: {overall_loss_rate:.2f}%')
print(f'  📈 Win/Loss Ratio: {total_wins/max(total_losses,1):.2f}x (Wins per Loss)')

# Top 10 by win rate
print(f'\n' + '-'*90)
print('⭐ TOP 10 STOCKS BY WIN RATE:')
print('-'*90)
sorted_by_wr = sorted(results, key=lambda x: (x.get('test_wins', 0) / max(x.get('test_wins', 0) + x.get('test_losses', 0), 1)) * 100, reverse=True)[:10]
for i, r in enumerate(sorted_by_wr, 1):
    wins = r.get('test_wins', 0)
    losses = r.get('test_losses', 0)
    total = wins + losses
    wr = (wins / max(total, 1)) * 100
    print(f'  {i:2d}. {r["symbol"]:12} | ✅ Wins: {wins:3d} | ❌ Loss: {losses:3d} | Win Rate: {wr:6.1f}%')

# Bottom 10 by win rate
print(f'\n' + '-'*90)
print('❌ BOTTOM 10 STOCKS BY WIN RATE (Needs Improvement):')
print('-'*90)
sorted_by_wr_bottom = sorted(results, key=lambda x: (x.get('test_wins', 0) / max(x.get('test_wins', 0) + x.get('test_losses', 0), 1)) * 100)[:10]
for i, r in enumerate(sorted_by_wr_bottom, 1):
    wins = r.get('test_wins', 0)
    losses = r.get('test_losses', 0)
    total = wins + losses
    wr = (wins / max(total, 1)) * 100
    print(f'  {i:2d}. {r["symbol"]:12} | ✅ Wins: {wins:3d} | ❌ Loss: {losses:3d} | Win Rate: {wr:6.1f}%')

# Win rate distribution
print(f'\n' + '-'*90)
print('📊 WIN RATE DISTRIBUTION:')
print('-'*90)

above_60 = [r for r in results if (r.get('test_wins', 0) / max(r.get('test_wins', 0) + r.get('test_losses', 0), 1)) * 100 >= 60]
above_50 = [r for r in results if 50 <= (r.get('test_wins', 0) / max(r.get('test_wins', 0) + r.get('test_losses', 0), 1)) * 100 < 60]
above_40 = [r for r in results if 40 <= (r.get('test_wins', 0) / max(r.get('test_wins', 0) + r.get('test_losses', 0), 1)) * 100 < 50]
above_30 = [r for r in results if 30 <= (r.get('test_wins', 0) / max(r.get('test_wins', 0) + r.get('test_losses', 0), 1)) * 100 < 40]
below_30 = [r for r in results if (r.get('test_wins', 0) / max(r.get('test_wins', 0) + r.get('test_losses', 0), 1)) * 100 < 30]

print(f'  ⭐ Excellent (60%+): {len(above_60):3d} stocks')
print(f'  ✅ Good (50-60%): {len(above_50):3d} stocks')
print(f'  🟡 Average (40-50%): {len(above_40):3d} stocks')
print(f'  ⚠️  Below Avg (30-40%): {len(above_30):3d} stocks')
print(f'  ❌ Poor (<30%): {len(below_30):3d} stocks')

print(f'\n' + '='*90 + '\n')
