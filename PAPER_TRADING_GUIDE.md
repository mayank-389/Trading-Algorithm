# PAPER TRADING PLATFORM GUIDE

Complete guide to using the new paper trading system for your institutional trading algorithm.

## Overview

The paper trading platform simulates real trading without executing actual orders on brokers. It provides:

- **Full Portfolio Tracking**: Monitor cash, positions, and total portfolio value
- **Real-time P&L Calculation**: Track gains/losses on open and closed positions
- **Performance Analytics**: Win rate, drawdown, profit factor, and more
- **Trade History**: Detailed record of all trades (entries, exits, P&L)
- **Risk Management**: Position sizing, stop loss/target enforcement
- **Dashboard**: Visual monitoring of performance metrics

## Quick Start

### 1. Enable Paper Trading Mode

The system runs in paper mode by default. Ensure in your `.env` file:

```
PAPER_MODE=true
TRADING_CAPITAL=100000
MAX_LOSS_PER_TRADE=30
```

Or set environment variable:
```powershell
$env:PAPER_MODE = "true"
```

### 2. Run Paper Trading

#### Option A: Interactive Mode
```powershell
cd "d:\Appication\Trading\Paper Trading"
.\venv\Scripts\python.exe paper_trading_runner.py
```

#### Option B: Through Main System
```powershell
python main_institutional.py
```

### 3. Core Components

#### PaperTrader (`paper_trader.py`)
Simulates trading and portfolio management:
```python
from paper_trader import PaperTrader

# Initialize
trader = PaperTrader(initial_capital=100000)

# Place a BUY order
result = trader.place_order(
    symbol='RELIANCE',
    quantity=10,
    entry_price=2500.0,
    stop_loss=2450.0,
    target_price=2600.0,
    signal='BUY'
)

# Get performance
summary = trader.get_performance_summary()
print(f"Total P&L: ₹{summary['total_return_pnl']}")
print(f"Win Rate: {summary['win_rate']:.1f}%")
```

#### PaperTradingDashboard (`paper_trading_dashboard.py`)
Displays performance metrics:
```python
from paper_trading_dashboard import PaperTradingDashboard

dashboard = PaperTradingDashboard(paper_trader)

# Display full dashboard
dashboard.display_full_dashboard()

# Or individual views
dashboard.display_portfolio_summary()
dashboard.display_open_positions(current_prices)
dashboard.display_recent_trades()
dashboard.display_performance_metrics()
```

#### PaperTradingRunner (`paper_trading_runner.py`)
Interactive trading interface:
```powershell
python paper_trading_runner.py
```

Menu options:
1. **Morning scan & execute** - Auto-scan stocks, identify signals, place trades
2. **Analyze specific stock** - Analyze any symbol with institutional algorithm
3. **Simulate position exit** - Exit positions at specified price
4. **View portfolio** - Portfolio summary and statistics
5. **View open positions** - Current positions with unrealized P&L
6. **View recent trades** - Last 10 closed trades
7. **View performance metrics** - Win rate, profit factor, etc.
8. **Export trades to CSV** - Save trade history for analysis

## Features

### Portfolio Management

#### Get Portfolio Value
```python
# Includes cash + position values
portfolio_value = trader.get_portfolio_value(current_prices)
```

#### Track Positions
```python
# Open positions dictionary
positions = trader.positions
# {symbol: {qty, entry_price, entry_time, stop_loss, target}}
```

#### Calculate Unrealized P&L
```python
unrealized_pnl, pnl_percent = trader.get_unrealized_pnl(current_prices)
print(f"Unrealized P&L: ₹{unrealized_pnl:.0f} ({pnl_percent:.2f}%)")
```

### Order Execution

#### Place BUY Order
```python
result = trader.place_order(
    symbol='INFY',
    quantity=5,
    entry_price=3500.0,
    stop_loss=3400.0,
    target_price=3700.0,
    signal='BUY'
)

if result['success']:
    print(f"✓ Trade executed: {result['symbol']}")
else:
    print(f"✗ Trade failed: {result['reason']}")
```

#### Place SELL Order (Exit)
```python
result = trader.place_order(
    symbol='INFY',
    quantity=5,
    entry_price=3650.0,  # Exit price
    stop_loss=0,
    target_price=0,
    signal='SELL'
)
```

### Exit Conditions

#### Check Stop Loss
```python
if trader.check_stop_loss('RELIANCE', current_price=2400):
    # Stop loss hit - close position
    trader.place_order('RELIANCE', qty, exit_price, 0, 0, 'SELL')
```

#### Check Target
```python
if trader.check_target('RELIANCE', current_price=2650):
    # Target reached - close position with profit
    trader.place_order('RELIANCE', qty, exit_price, 0, 0, 'SELL')
```

### Performance Tracking

#### Get Performance Summary
```python
summary = trader.get_performance_summary(current_prices)

# Returns:
# {
#     'capital': 100000,
#     'portfolio_value': 102500,
#     'total_return_pnl': 2500,
#     'total_return_percent': 2.5,
#     'total_trades': 10,
#     'winning_trades': 8,
#     'losing_trades': 2,
#     'win_rate': 80.0,
#     'max_drawdown': -1500,
#     'consecutive_losses': 0,
#     ... more metrics
# }
```

#### View Trade History
```python
# Closed trades with P&L
for trade in trader.closed_trades:
    print(f"{trade['symbol']}: {trade['pnl']:.0f} ({trade['pnl_percent']:.2f}%)")

# Export to CSV
trader.export_trades_to_csv('trade_history.csv')
```

### State Management

#### Save Portfolio State
```python
# Save to JSON for backup/recovery
trader.save_state('my_portfolio.json')
```

#### Load Portfolio State
```python
# Restore from saved state
trader.load_state('my_portfolio.json')
```

## Integration with Main Trading System

### Using Paper Trader in Main System
```python
from main_institutional import ProfessionalTradingSystem

# Initialize (auto uses paper trader)
trading_sys = ProfessionalTradingSystem()  # Paper mode by default

# Access paper trader
paper_trader = trading_sys.paper_trader

# Execute institutional trades as paper trades
signal = trading_sys.morning_scan()[0]
trading_sys.place_trade(signal)  # Automatically uses paper trader
```

### Display Dashboard
```python
from paper_trading_dashboard import PaperTradingDashboard

dashboard = PaperTradingDashboard(trading_sys.paper_trader)
dashboard.display_full_dashboard()
```

## Performance Metrics Explained

### Win Rate
Percentage of trades that made profits:
```
Win Rate = (Winning Trades / Total Trades) × 100
```
Target: 78-85% (your institutional algorithm goal)

### Profit Factor
Ratio of profits to losses:
```
Profit Factor = Total Wins / |Total Losses|
```
Good: > 2.0, Excellent: > 3.0

### Payoff Ratio
Average win size vs average loss size:
```
Payoff Ratio = Avg Win / |Avg Loss|
```
Optimal: > 1.5

### Expectancy
Average profit per trade:
```
Expectancy = Total P&L / Total Trades
```

### Max Drawdown
Largest peak-to-trough decline:
```
Max Drawdown = Lowest Portfolio Value - Highest Portfolio Value
```

### Sharpe Ratio (Advanced)
Risk-adjusted returns (requires time series data)

## Workflow Examples

### Example 1: Morning Trading Session
```python
runner = PaperTradingRunner()

# Run morning scan and auto-execute
runner.run_morning_scan()

# Display portfolio
runner.dashboard.display_portfolio_summary()

# Check if any positions should exit
current_prices = {'RELIANCE': 2550, 'TCS': 3800}
runner.check_exit_conditions(current_prices)

# Show open positions
runner.dashboard.display_open_positions(current_prices)
```

### Example 2: Manual Trade Entry
```python
# User specifies a trade manually
signal = {
    'symbol': 'INFY',
    'signal': 'BUY',
    'entry_price': 3500,
    'stop_loss': 3400,
    'target_price': 3700,
    'quantity': 5
}

trading_sys.place_trade(signal)

# Check current P&L
summary = trading_sys.paper_trader.get_performance_summary()
print(f"Portfolio: ₹{summary['portfolio_value']:.0f}")
```

### Example 3: End-of-Day Analysis
```python
# Export daily trades
trader.export_trades_to_csv('daily_trades.csv')

# Check performance
summary = trader.get_performance_summary()
print(f"Today's P&L: ₹{summary['daily_pnl']:.0f}")
print(f"Total Trades: {summary['total_trades']}")
print(f"Win Rate: {summary['win_rate']:.1f}%")

# Save state for next day
trader.save_state()
```

## Important Notes

### Paper Trading Assumptions
1. **Instant Execution**: Orders execute at specified prices immediately
2. **No Slippage**: Real trading might have price differences
3. **No Broker Fees**: Real trading includes commissions
4. **Market Hours**: Assumes trading during market hours
5. **Liquidity**: Assumes sufficient liquidity for all trade sizes

### Real vs Paper Mode
When not in PAPER_MODE:
- Trades are executed on actual brokers (Zerodha/Upstox)
- Real capital is at risk
- Actual market slippage applies
- Broker fees are deducted

### Best Practices
1. **Backtest First**: Run backtests before paper trading
2. **Paper Trade First**: Always paper trade strategies before going live
3. **Track Everything**: Use exports and dashboards to analyze performance
4. **Monitor Daily**: Check dashboard daily for performance metrics
5. **Adjust Parameters**: Use paper trading results to refine algorithm

## Troubleshooting

### No Signals Generated
- Check institutional algorithm confidence threshold
- Ensure sufficient historical data (>50 candles needed)
- Verify PAPER_MODE is set correctly

### Insufficient Cash Error
- Reduce position size via algorithm parameters
- Close existing positions
- Increase TRADING_CAPITAL in `.env`

### Position Not Exiting
- Manually trigger exit: `runner.simulate_exit()`
- Check stop loss/target prices are realistic
- Verify current prices are being provided

### Performance Metrics Are Zero
- Ensure trades have been executed
- Check paper_trader.closed_trades is not empty
- Call get_performance_summary() after trades close

## Next Steps

1. **Run morning scans** daily to identify signals
2. **Paper trade** for 1-2 weeks to validate algorithm
3. **Monitor metrics**: Track win rate, drawdown, profit factor
4. **Analyze trades**: Export to CSV and analyze why trades win/loss
5. **Optimize**: Adjust parameters based on paper trading results
6. **Go Live**: Once satisfied with 78%+ win rate, switch to live mode

## Support

For issues or questions:
1. Check logs in console
2. Review trade history and closed trades
3. Validate signal generation with morning scan
4. Ensure all data is available for analysis
