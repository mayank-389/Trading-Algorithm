"""
INTELLIGENT AUTONOMOUS TRADING PLATFORM
Complete auto-trading system with:
- Smart stock screening & ranking
- Real-time entry/exit signals
- Automatic trade execution
- Position monitoring & auto-exit
- News-driven insights
- Live dashboard

Run this for fully automated trading!
"""

import os
import sys
import logging
import time
from datetime import datetime, timedelta
import pandas as pd
from typing import Dict, List, Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import components
try:
    from main_institutional import ProfessionalTradingSystem
    from smart_stock_screener import SmartStockScreener
    from entry_exit_signals import EntryExitSignalGenerator
    from autonomous_executor import AutonomousTradingExecutor
    from paper_trader import PaperTrader
    from paper_trading_dashboard import PaperTradingDashboard
except ImportError as e:
    logger.error(f"Import error: {e}")
    sys.exit(1)


class IntelligentAutonomousTradingPlatform:
    """
    Complete automated trading platform combining:
    - SmartStockScreener: Identifies best Indian stocks
    - EntryExitSignals: Generates precise entry/exit levels
    - AutonomousExecutor: Auto-executes and manages trades
    - PaperTrader: Simulates trading with P&L tracking
    
    Features:
    - Morning scan to find best opportunities
    - Auto-execute trades when signals are triggered
    - Real-time position monitoring
    - Auto-exit on stop loss or target
    - Continuous monitoring loop
    - Performance tracking
    """
    
    def __init__(self):
        """Initialize the complete trading platform"""
        
        logger.info("\n" + "="*80)
        logger.info("INTELLIGENT AUTONOMOUS TRADING PLATFORM")
        logger.info("="*80)
        
        # Initialize core components
        self.trading_system = ProfessionalTradingSystem()
        self.paper_trader = self.trading_system.paper_trader
        self.dashboard = PaperTradingDashboard(self.paper_trader)
        
        self.screener = SmartStockScreener()
        self.signal_gen = EntryExitSignalGenerator()
        self.executor = AutonomousTradingExecutor(self.paper_trader)
        
        # Configuration
        self.max_active_trades = 5
        self.scan_interval = 300  # 5 minutes
        self.monitor_interval = 60  # 1 minute
        self.min_confidence = 75
        
        # State
        self.is_running = False
        self.session_start = datetime.now()
        self.last_scan = None
        self.scanned_stocks = []
        
        logger.info("✓ Platform initialized successfully\n")
    
    def display_welcome_banner(self):
        """Display welcome banner"""
        
        print(f"\n{'='*80}")
        print(f"🤖 INTELLIGENT AUTONOMOUS TRADING PLATFORM")
        print(f"{'='*80}")
        print(f"\nCapital:           ₹{self.paper_trader.initial_capital:,.0f}")
        print(f"Daily Limit:       {self.executor.paper_trader.max_daily_trades} trades")
        print(f"Max Open Trades:   {self.max_active_trades}")
        print(f"Auto-Enter:        {'ENABLED ✓' if self.executor.auto_enter else 'DISABLED ✗'}")
        print(f"Auto-Exit:         {'ENABLED ✓' if self.executor.auto_exit else 'DISABLED ✗'}")
        print(f"Trailing Stop:     {'ENABLED ✓' if self.executor.use_trailing_stop else 'DISABLED ✗'}")
        print(f"\nMode:              PAPER (Simulated Trading)")
        print(f"Session Start:     {self.session_start.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*80}\n")
    
    def run_morning_scan(self) -> List[Dict]:
        """
        Run intelligent morning stock scan
        
        Returns:
            List of stocks with signals ready for trading
        """
        
        logger.info("\n" + ">"*80)
        logger.info("MORNING SCAN: SCREENING INDIAN STOCKS")
        logger.info(">"*80 + "\n")
        
        # Step 1: Screen and rank all stocks
        ranked_stocks = self.screener.rank_stocks(limit=30)
        
        if not ranked_stocks:
            logger.warning("No stocks found during scan")
            return []
        
        # Display top opportunities
        self.screener.display_top_stocks(ranked_stocks, limit=15)
        
        # Step 2: Generate entry/exit signals for top stocks
        trading_signals = []
        
        logger.info(f"\nGenerating entry/exit signals for top {len(ranked_stocks[:10])} stocks...\n")
        
        for stock in ranked_stocks[:10]:
            try:
                symbol = stock['symbol']
                score = stock['score']
                
                # Skip low confidence stocks
                if score < self.min_confidence:
                    logger.debug(f"  {symbol}: Skipped (score {score:.0f} < {self.min_confidence})")
                    continue
                
                # Fetch fresh data
                df = self.screener.get_stock_data(symbol, period='90d')
                
                if df is None or df.empty:
                    continue
                
                # Generate entry/exit signal
                signal = self.signal_gen.generate_entry_exit_signal(
                    symbol=symbol,
                    df=df,
                    signal_type='BUY',
                    confidence=score
                )
                
                if signal:
                    signal['screener_score'] = score
                    signal['stock_data'] = stock
                    trading_signals.append(signal)
                    
                    logger.info(f"  ✓ {symbol}: Entry ₹{signal['entry']['price']:.2f}, "
                              f"Target ₹{signal['target']['price']:.2f}, "
                              f"SL ₹{signal['stop_loss']['price']:.2f}")
            
            except Exception as e:
                logger.debug(f"  {symbol}: Error generating signal - {e}")
                continue
        
        # Sort by confidence
        trading_signals.sort(key=lambda x: x['confidence'], reverse=True)
        
        self.scanned_stocks = trading_signals
        self.last_scan = datetime.now()
        
        logger.info(f"\n{'-'*80}")
        logger.info(f"SCAN COMPLETE: {len(trading_signals)} signals with high confidence")
        logger.info(f"{'-'*80}\n")
        
        return trading_signals
    
    def auto_execute_trades(self, signals: List[Dict]) -> int:
        """
        Auto-execute trades from generated signals
        
        Returns:
            Number of trades executed
        """
        
        if len(self.executor.get_open_positions()) >= self.max_active_trades:
            logger.warning(f"Max active trades ({self.max_active_trades}) reached. Skipping new entries.")
            return 0
        
        executed = 0
        
        for signal in signals:
            if len(self.executor.get_open_positions()) >= self.max_active_trades:
                break
            
            symbol = signal['symbol']
            
            # Check if already in position
            if symbol in self.executor.monitored_trades:
                if self.executor.monitored_trades[symbol]['status'] == 'OPEN':
                    logger.debug(f"{symbol}: Already in open position")
                    continue
            
            # Execute entry
            if self.executor.execute_entry_signal(signal):
                executed += 1
        
        return executed
    
    def monitor_positions(self) -> int:
        """
        Monitor open positions and execute exits
        
        Returns:
            Number of positions closed
        """
        
        logger.info("\n" + "~"*80)
        logger.info("POSITION MONITORING CYCLE")
        logger.info("~"*80 + "\n")
        
        open_positions = self.executor.get_open_positions()
        
        if not open_positions:
            logger.info("No open positions to monitor")
            return 0
        
        logger.info(f"Monitoring {len(open_positions)} open positions...")
        
        # Simulate fetching current market prices
        # In real implementation, this would fetch live prices
        current_prices = {}
        for trade in open_positions:
            symbol = trade['symbol']
            df = self.screener.get_stock_data(symbol, period='5d')
            if df is not None and not df.empty:
                current_prices[symbol] = df['close'].iloc[-1]
        
        # Process monitoring cycle
        cycle_summary = self.executor.process_cycle(current_prices)
        
        logger.info(f"Cycle complete: {cycle_summary['exits_executed']} positions closed")
        
        return cycle_summary['exits_executed']
    
    def display_status(self):
        """Display current platform status"""
        
        open_pos = self.executor.get_open_positions()
        perf = self.executor.get_performance_summary()
        portfolio = self.paper_trader.get_performance_summary()
        
        print(f"\n{'='*80}")
        print(f"PLATFORM STATUS - {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*80}\n")
        
        # Portfolio status
        print("💰 PORTFOLIO:")
        print(f"  Capital:         ₹{portfolio['capital']:,.0f}")
        print(f"  Portfolio Value: ₹{portfolio['portfolio_value']:,.0f}")
        print(f"  Total P&L:       ₹{portfolio['total_return_pnl']:,.0f} ({portfolio['total_return_percent']:.2f}%)")
        print(f"  Cash Available:  ₹{self.paper_trader.cash:,.0f}")
        
        # Trading status
        print(f"\n📊 TRADING:")
        print(f"  Open Positions:  {len(open_pos)}/{self.max_active_trades}")
        print(f"  Trades Today:    {self.executor.paper_trader.trades_today}/{self.executor.paper_trader.max_daily_trades}")
        
        # Performance
        print(f"\n📈 PERFORMANCE:")
        print(f"  Total Trades:    {perf['trades_executed']}")
        print(f"  Win Rate:        {perf['win_rate']:.1f}% ({perf['winning_trades']}/{perf['trades_executed']})")
        print(f"  Total Executed P&L: ₹{perf['total_pnl']:.0f}")
        
        if perf['profit_factor'] > 0:
            print(f"  Profit Factor:   {perf['profit_factor']:.2f}")
        
        # Open positions
        if open_pos:
            print(f"\n🟢 OPEN POSITIONS:")
            for trade in open_pos[:5]:
                unrealized = (trade['highest_price'] - trade['entry_price']) * trade['quantity']
                print(f"  {trade['symbol']}: +₹{unrealized:.0f} ({unrealized/(trade['entry_price']*trade['quantity'])*100:.1f}%)")
        
        print(f"\n{'='*80}\n")
    
    def run_automated_mode(self, duration_minutes: int = 60):
        """
        Run automated trading mode
        
        Continuously:
        1. Scan for new opportunities
        2. Execute trades when signals appear
        3. Monitor open positions
        4. Exit on stop loss/target
        
        Args:
            duration_minutes: How long to run (0 = indefinite)
        """
        
        self.display_welcome_banner()
        
        start_time = datetime.now()
        cycle_count = 0
        
        logger.info("🤖 ENTERING AUTOMATED TRADING MODE\n")
        logger.info(f"Will run for {duration_minutes} minutes" if duration_minutes > 0 else "Will run indefinitely")
        logger.info("(Press Ctrl+C to stop)\n")
        
        try:
            while True:
                cycle_count += 1
                cycle_start = datetime.now()
                
                logger.info(f"\n{'='*80}")
                logger.info(f"CYCLE {cycle_count} - {cycle_start.strftime('%H:%M:%S')}")
                logger.info(f"{'='*80}\n")
                
                # Step 1: Scan for new opportunities
                signals = self.run_morning_scan()
                
                # Step 2: Auto-execute trades
                if signals:
                    executed = self.auto_execute_trades(signals[:self.max_active_trades])
                    if executed > 0:
                        logger.info(f"✅ Auto-executed {executed} trades\n")
                
                # Step 3: Monitor positions
                if self.executor.get_open_positions():
                    closed = self.monitor_positions()
                
                # Display status
                self.display_status()
                
                # Check duration
                if duration_minutes > 0:
                    elapsed = (datetime.now() - start_time).total_seconds() / 60
                    if elapsed > duration_minutes:
                        logger.info(f"Duration limit reached ({duration_minutes} minutes)")
                        break
                
                # Wait before next cycle
                cycle_duration = (datetime.now() - cycle_start).total_seconds()
                wait_time = max(1, self.scan_interval - cycle_duration)
                
                logger.info(f"Waiting {wait_time:.0f}s until next cycle...")
                time.sleep(wait_time)
        
        except KeyboardInterrupt:
            logger.info("\n✋ Stopping automated mode...")
        
        # Final summary
        self.display_final_summary()
    
    def display_final_summary(self):
        """Display final trading session summary"""
        
        duration = datetime.now() - self.session_start
        perf = self.executor.get_performance_summary()
        portfolio = self.paper_trader.get_performance_summary()
        
        print(f"\n\n{'='*80}")
        print(f"TRADING SESSION SUMMARY")
        print(f"{'='*80}\n")
        
        print(f"Session Duration:  {duration.seconds // 3600}h {(duration.seconds % 3600) // 60}m")
        print(f"Start Time:        {self.session_start.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"End Time:          {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        print(f"\n💰 FINAL RESULTS:")
        print(f"  Starting Capital: ₹{portfolio['capital']:,.0f}")
        print(f"  Final Portfolio:  ₹{portfolio['portfolio_value']:,.0f}")
        print(f"  Total Gain:       ₹{portfolio['total_return_pnl']:+,.0f}")
        print(f"  Return %:         {portfolio['total_return_percent']:+.2f}%")
        
        print(f"\n📊 TRADING STATS:")
        print(f"  Trades Executed:  {perf['trades_executed']}")
        print(f"  Winning Trades:   {perf['winning_trades']} ({perf['win_rate']:.1f}%)")
        print(f"  Losing Trades:    {perf['losing_trades']}")
        print(f"  Best Trade:       ₹{perf['best_trade']:+,.0f}")
        print(f"  Worst Trade:      ₹{perf['worst_trade']:+,.0f}")
        
        if perf['profit_factor'] > 0:
            print(f"  Profit Factor:    {perf['profit_factor']:.2f}")
        
        print(f"\n🎯 ASSESSMENT:")
        if portfolio['total_return_percent'] > 0 and perf['win_rate'] >= 75:
            print(f"  ✅ EXCELLENT! Algorithm performing well")
            print(f"     Ready for live trading with real capital")
        elif portfolio['total_return_percent'] > 0 and perf['win_rate'] >= 60:
            print(f"  ✓ GOOD - Continue monitoring and optimizing")
        elif perf['trades_executed'] == 0:
            print(f"  ⚠ NO TRADES - Consider adjusting parameters")
        else:
            print(f"  ✗ NEEDS IMPROVEMENT - Back-test before live")
        
        print(f"\n{'='*80}\n")
    
    def display_menu(self):
        """Display main menu"""
        
        print(f"\n{'='*80}")
        print(f"INTELLIGENT AUTONOMOUS TRADING PLATFORM")
        print(f"{'='*80}")
        print(f"1. Run automated trading (60 minutes)")
        print(f"2. Run one trading cycle (scan & execute)")
        print(f"3. Monitor positions")
        print(f"4. View platform status")
        print(f"5. View recent trades")
        print(f"6. Quick morning scan")
        print(f"7. Stock analysis (specific)")
        print(f"8. Settings")
        print(f"9. Export results")
        print(f"0. Exit")
        
        choice = input(f"\nSelect option (0-9): ").strip()
        return choice
    
    def run_interactive(self):
        """Run interactive mode"""
        
        while True:
            try:
                choice = self.display_menu()
                
                if choice == '1':
                    duration = input("Duration (minutes, 0=infinite): ")
                    try:
                        minutes = int(duration) if duration else 60
                        self.run_automated_mode(minutes)
                    except ValueError:
                        logger.error("Invalid duration")
                
                elif choice == '2':
                    signals = self.run_morning_scan()
                    if signals:
                        self.auto_execute_trades(signals)
                
                elif choice == '3':
                    self.monitor_positions()
                
                elif choice == '4':
                    self.display_status()
                
                elif choice == '5':
                    self.executor.display_trade_log()
                
                elif choice == '6':
                    signals = self.run_morning_scan()
                    self.screener.display_top_stocks(
                        [{'symbol': s['symbol'], 'score': s['confidence'], 
                          'current_price': s['entry']['current_price'],
                          'signal': '🟢 BUY', 'tech_data': {}}
                         for s in signals],
                        limit=10
                    )
                
                elif choice == '7':
                    symbol = input("Enter stock symbol (e.g., RELIANCE): ").strip().upper()
                    df = self.screener.get_stock_data(symbol)
                    if df is not None:
                        signal = self.signal_gen.generate_entry_exit_signal(symbol, df, confidence=75)
                        self.signal_gen.display_trading_plan(signal)
                
                elif choice == '8':
                    self.show_settings()
                
                elif choice == '9':
                    self.paper_trader.export_trades_to_csv('auto_trades.csv')
                    logger.info("✓ Trades exported to auto_trades.csv")
                
                elif choice == '0':
                    logger.info("Exiting...")
                    self.paper_trader.save_state()
                    break
                
                else:
                    print("Invalid option")
            
            except KeyboardInterrupt:
                logger.info("\nExiting...")
                self.paper_trader.save_state()
                break
            except Exception as e:
                logger.error(f"Error: {e}")
    
    def show_settings(self):
        """Show and modify settings"""
        
        print(f"\n{'='*80}")
        print("SETTINGS")
        print(f"{'='*80}")
        print(f"1. Auto-Enter:      {self.executor.auto_enter}")
        print(f"2. Auto-Exit:       {self.executor.auto_exit}")
        print(f"3. Trailing Stop:   {self.executor.use_trailing_stop} ({self.executor.trailing_stop_percent}%)")
        print(f"4. Max Open Trades: {self.max_active_trades}")
        print(f"5. Min Confidence:  {self.min_confidence}%")
        print(f"{'='*80}\n")


def main():
    """Main entry point"""
    
    try:
        platform = IntelligentAutonomousTradingPlatform()
        platform.run_interactive()
    
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
