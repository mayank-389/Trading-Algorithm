"""
PAPER TRADING QUICK TEST
Demonstrates the paper trading system with sample trades

Run this to verify everything is working correctly:
    python test_paper_trading.py
"""

import logging
from datetime import datetime
from paper_trader import PaperTrader
from paper_trading_dashboard import PaperTradingDashboard

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_paper_trading():
    """Run a quick test of the paper trading system"""
    
    print("\n" + "="*80)
    print("PAPER TRADING SYSTEM - QUICK TEST")
    print("="*80 + "\n")
    
    # Initialize paper trader
    logger.info("1. Initializing Paper Trader with ₹100,000...")
    trader = PaperTrader(initial_capital=100000)
    dashboard = PaperTradingDashboard(trader)
    
    print("\n" + "-"*80)
    print("2. EXECUTING SAMPLE TRADES")
    print("-"*80)
    
    # Trade 1: BUY RELIANCE
    logger.info("\nTrade 1: BUY RELIANCE")
    result1 = trader.place_order(
        symbol='RELIANCE',
        quantity=10,
        entry_price=2500.0,
        stop_loss=2450.0,
        target_price=2650.0,
        signal='BUY'
    )
    print(f"Status: {result1['reason'] if not result1['success'] else 'SUCCESS'}")
    
    # Trade 2: BUY TCS
    logger.info("\nTrade 2: BUY TCS")
    result2 = trader.place_order(
        symbol='TCS',
        quantity=5,
        entry_price=3800.0,
        stop_loss=3700.0,
        target_price=4000.0,
        signal='BUY'
    )
    print(f"Status: {result2['reason'] if not result2['success'] else 'SUCCESS'}")
    
    # Trade 3: BUY INFY
    logger.info("\nTrade 3: BUY INFY")
    result3 = trader.place_order(
        symbol='INFY',
        quantity=8,
        entry_price=3500.0,
        stop_loss=3400.0,
        target_price=3700.0,
        signal='BUY'
    )
    print(f"Status: {result3['reason'] if not result3['success'] else 'SUCCESS'}")
    
    # Display open positions
    print("\n" + "-"*80)
    print("3. OPEN POSITIONS AFTER ENTRIES")
    print("-"*80 + "\n")
    
    current_prices = {
        'RELIANCE': 2520.0,  # +20 = +200 P&L
        'TCS': 3850.0,       # +50 = +250 P&L
        'INFY': 3550.0       # +50 = +400 P&L
    }
    
    dashboard.display_open_positions(current_prices)
    
    # Display current portfolio
    print("-"*80)
    print("4. PORTFOLIO AFTER ENTRIES")
    print("-"*80)
    dashboard.display_portfolio_summary(current_prices)
    
    # Close Trade 1 (RELIANCE) with profit
    print("-"*80)
    print("5. CLOSING RELIANCE FOR PROFIT")
    print("-"*80 + "\n")
    
    logger.info("Selling RELIANCE at ₹2600 (profit: ₹1000)")
    result_close1 = trader.place_order(
        symbol='RELIANCE',
        quantity=10,
        entry_price=2600.0,
        stop_loss=0,
        target_price=0,
        signal='SELL'
    )
    
    # Close Trade 2 (TCS) with loss
    print()
    logger.info("Selling TCS at ₹3750 (loss: -₹250)")
    result_close2 = trader.place_order(
        symbol='TCS',
        quantity=5,
        entry_price=3750.0,
        stop_loss=0,
        target_price=0,
        signal='SELL'
    )
    
    # Display portfolio after closes
    print("\n" + "-"*80)
    print("6. PORTFOLIO AFTER PARTIAL CLOSES")
    print("-"*80)
    dashboard.display_portfolio_summary(current_prices)
    
    # Display recent trades
    print("-"*80)
    print("7. CLOSED TRADES")
    print("-"*80)
    dashboard.display_recent_trades()
    
    # Display performance metrics
    print("-"*80)
    print("8. PERFORMANCE METRICS")
    print("-"*80)
    dashboard.display_performance_metrics()
    
    # Display summary
    print("-"*80)
    print("9. PERFORMANCE SUMMARY")
    print("-"*80)
    summary = trader.get_performance_summary(current_prices)
    
    print(f"\n  Starting Capital:       ₹{summary['capital']:>12,.0f}")
    print(f"  Current Portfolio:      ₹{summary['portfolio_value']:>12,.0f}")
    print(f"  Total Return:           ₹{summary['total_return_pnl']:>12,.0f}")
    print(f"  Return %:               {summary['total_return_percent']:>12.2f}%")
    print(f"\n  Total Trades:           {summary['total_trades']:>12}")
    print(f"  Win Rate:               {summary['win_rate']:>12.1f}%")
    print(f"  Open Positions:         {summary['open_positions']:>12}")
    print(f"  Max Drawdown:           ₹{summary['max_drawdown']:>12,.0f}")
    
    # Save state
    print("\n" + "-"*80)
    print("10. SAVING PORTFOLIO STATE")
    print("-"*80 + "\n")
    trader.save_state('test_portfolio.json')
    logger.info("✓ Portfolio state saved to test_portfolio.json")
    
    # Export trades
    trader.export_trades_to_csv('test_trades.csv')
    logger.info("✓ Trade history exported to test_trades.csv")
    
    print("\n" + "="*80)
    print("✓ PAPER TRADING SYSTEM TEST COMPLETE")
    print("="*80)
    print("\nNext Steps:")
    print("1. Run paper_trading_runner.py for interactive trading")
    print("2. Or integrate paper_trader.py into your own scripts")
    print("3. Check paper_trading_guide.md for detailed documentation")
    print("\n")


if __name__ == "__main__":
    try:
        test_paper_trading()
    except Exception as e:
        logger.error(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
