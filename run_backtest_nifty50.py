"""
Quick Backtest Runner - Test new simplified algorithm on Nifty 50
"""

from backtest import BacktestEngine
import json
import sys

# Nifty 50 stocks
NIFTY_50 = [
    'RELIANCE', 'TCS', 'INFY', 'HDFC', 'ICICIBANK', 'HCLTECH', 'WIPRO', 
    'ASIANPAINT', 'MARUTI', 'LT', 'BAJAJFINSV', 'ITC', 'SBILIFE', 
    'SUNPHARMA', 'HINDUNILVR', 'KOTAKBANK', 'AXISBANK', 'BAJAJHLDNG',
    'TITAN', 'M&M', 'BHARTIARTL', 'HDFCBANK', 'ULTRACEMCO', 'NESTLEIND',
    'POWERGRID'
]

print("=" * 80, file=sys.stderr)
print("BACKTEST RUNNER: Testing Simplified 4-Factor Algorithm", file=sys.stderr)
print("=" * 80, file=sys.stderr)
print(f"\nTesting {len(NIFTY_50)} Nifty 50 stocks over 90 days...", file=sys.stderr)
print(f"Target: Win Rate >= 70%, Profit Factor >= 1.5\n", file=sys.stderr)

# Run backtest
backtester = BacktestEngine()
result = backtester.backtest_portfolio(NIFTY_50, days=90, capital=100000)

if result and isinstance(result, dict):
    # Extract detailed results
    metrics = result.get('metrics', {})
    trades = result.get('trades', [])
    
    print("\n" + "=" * 80, file=sys.stderr)
    print("KEY METRICS SUMMARY:", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    print(f"Win Rate:              {metrics.get('win_rate', 0)}%", file=sys.stderr)
    print(f"Total Profit:          Rs {metrics.get('total_profit', 0):,.0f}", file=sys.stderr)
    print(f"Total Trades:          {metrics.get('total_trades', 0)}", file=sys.stderr)
    print(f"Winning Trades:        {metrics.get('wins', 0)}", file=sys.stderr)
    print(f"Losing Trades:         {metrics.get('losses', 0)}", file=sys.stderr)
    print(f"Time Exits:            {metrics.get('time_exits', 0)}", file=sys.stderr)
    print(f"Profit Factor:         {metrics.get('profit_factor', 0)}", file=sys.stderr)
    print(f"Max Drawdown:          {metrics.get('max_drawdown', 0)}%", file=sys.stderr)
    print(f"ROI:                   {metrics.get('roi', 0)}%", file=sys.stderr)
    print(f"Avg Profit/Trade:      Rs {metrics.get('avg_profit_per_trade', 0):.2f}", file=sys.stderr)
    print(f"Avg Hold Days:         {metrics.get('avg_hold_days', 0)}", file=sys.stderr)
    print(f"Best Trade:            Rs {metrics.get('best_trade', 0):.2f}", file=sys.stderr)
    print(f"Worst Trade:           Rs {metrics.get('worst_trade', 0):.2f}", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    
    # Analysis
    win_rate = metrics.get('win_rate', 0)
    profit_factor = metrics.get('profit_factor', 0)
    
    if win_rate >= 70 and profit_factor >= 1.5:
        print("\nRESULT: APPROVED FOR LIVE TRADING", file=sys.stderr)
    elif win_rate >= 70:
        print("\nRESULT: WIN RATE TARGET MET - Profit factor needs improvement", file=sys.stderr)
    else:
        print(f"\nRESULT: NEEDS OPTIMIZATION - Win rate {win_rate}% below 70% target", file=sys.stderr)
else:
    print("ERROR: No trades generated. Check if signals are being generated properly.", file=sys.stderr)
