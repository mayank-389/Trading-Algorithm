"""
PAPER TRADING RUNNER
Standalone script to run paper trading with the institutional algorithm

Usage:
    python paper_trading_runner.py
"""

import os
import sys
import logging
from dotenv import load_dotenv
import pandas as pd
from typing import Dict, Optional, List
from datetime import datetime

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import modules
try:
    from main_institutional import ProfessionalTradingSystem
    from paper_trader import PaperTrader
    from paper_trading_dashboard import PaperTradingDashboard
except ImportError as e:
    logger.error(f"Import error: {e}")
    sys.exit(1)


class PaperTradingRunner:
    """
    Paper Trading Runner - Orchestrates simulated trading
    
    Features:
    - Auto-runs institutional algorithm signals
    - Simulates market conditions
    - Tracks performance
    - Provides real-time dashboard
    """
    
    def __init__(self):
        """Initialize paper trading runner"""
        
        logger.info("\n" + "="*80)
        logger.info("PAPER TRADING PLATFORM INITIALIZATION")
        logger.info("="*80)
        
        # Initialize trading system (paper mode)
        os.environ['PAPER_MODE'] = 'true'  # Force paper mode
        self.trading_system = ProfessionalTradingSystem()
        
        self.paper_trader = self.trading_system.paper_trader
        self.dashboard = PaperTradingDashboard(self.paper_trader)
        
        logger.info("✓ Paper Trading Platform ready\n")
    
    def run_morning_scan(self):
        """Run morning scan and execute trades"""
        
        logger.info("\nStarting morning scan...")
        signals = self.trading_system.morning_scan()
        
        if not signals:
            logger.info("No high-confidence signals found")
            return 0
        
        logger.info(f"\nFound {len(signals)} signals. Processing trades...\n")
        
        executed = 0
        for signal in signals:
            # Auto-execute paper trades
            if self.trading_system.place_trade(signal):
                executed += 1
        
        logger.info(f"\n✓ Executed {executed} paper trades")
        return executed
    
    def simulate_position_exit(self, symbol: str, exit_price: float) -> bool:
        """
        Simulate position exit at given price
        
        Args:
            symbol: Stock symbol
            exit_price: Price at which to exit
        
        Returns:
            True if exit successful, False otherwise
        """
        
        if symbol not in self.paper_trader.positions:
            logger.warning(f"No open position for {symbol}")
            return False
        
        position = self.paper_trader.positions[symbol]
        entry_price = position['entry_price']
        qty = position['qty']
        pnl = (exit_price - entry_price) * qty
        pnl_percent = (pnl / (entry_price * qty) * 100)
        
        # Execute exit
        result = self.paper_trader.place_order(
            symbol=symbol,
            quantity=qty,
            entry_price=exit_price,
            stop_loss=0,
            target_price=0,
            signal='SELL',
            timestamp=pd.Timestamp.now()
        )
        
        if result['success']:
            logger.info(f"Position closed: {symbol}")
            logger.info(f"  P&L: ₹{pnl:.0f} ({pnl_percent:.2f}%)")
            return True
        
        return False
    
    def check_exit_conditions(self, current_prices: Dict[str, float]):
        """
        Check if any positions should be exited (SL/Target)
        
        Args:
            current_prices: Current market prices {symbol: price}
        """
        
        positions_to_close = []
        
        for symbol in list(self.paper_trader.positions.keys()):
            current_price = current_prices.get(symbol)
            if current_price is None:
                continue
            
            # Check stop loss
            if self.paper_trader.check_stop_loss(symbol, current_price):
                positions_to_close.append((symbol, current_price, 'STOP_LOSS'))
            
            # Check target
            elif self.paper_trader.check_target(symbol, current_price):
                positions_to_close.append((symbol, current_price, 'TARGET'))
        
        # Close positions
        for symbol, price, reason in positions_to_close:
            logger.info(f"{reason}: Closing {symbol} at ₹{price:.2f}")
            self.simulate_position_exit(symbol, price)
    
    def display_menu(self):
        """Display main menu"""
        
        print(f"\n{'='*80}")
        print("PAPER TRADING PLATFORM")
        print(f"{'='*80}")
        print("1. Morning scan & execute trades")
        print("2. Analyze specific stock")
        print("3. Simulate position exit")
        print("4. View portfolio")
        print("5. View open positions")
        print("6. View recent trades")
        print("7. View performance metrics")
        print("8. Export trades to CSV")
        print("9. Settings")
        print("0. Exit")
        
        choice = input("\nSelect option (0-9): ").strip()
        return choice
    
    def analyze_stock(self):
        """Analyze a specific stock"""
        
        symbol = input("\nEnter stock symbol (e.g., RELIANCE): ").strip().upper()
        
        try:
            logger.info(f"Fetching data for {symbol}...")
            df = self.trading_system.broker.fetch_data(symbol, '1h', days=30)
            
            if df is None or df.empty:
                logger.error(f"No data available for {symbol}")
                return
            
            logger.info(f"Analyzing {symbol}...")
            analysis = self.trading_system.analyze_stock(symbol, df)
            
            if analysis:
                self.trading_system.display_signal(analysis)
                
                response = input("\nExecute paper trade? (yes/no): ").strip().lower()
                if response in ['y', 'yes']:
                    if self.trading_system.place_trade(analysis):
                        logger.info("✓ Paper trade executed")
                    else:
                        logger.warning("Trade execution failed")
            else:
                logger.info(f"No high-confidence signal for {symbol}")
        
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
    
    def simulate_exit(self):
        """Simulate exiting a position"""
        
        if not self.paper_trader.positions:
            print("\nNo open positions")
            return
        
        print("\nOpen positions:")
        for i, symbol in enumerate(self.paper_trader.positions.keys(), 1):
            position = self.paper_trader.positions[symbol]
            print(f"  {i}. {symbol} - Entry: ₹{position['entry_price']:.2f}, Qty: {position['qty']}")
        
        symbol = input("\nSymbol to close: ").strip().upper()
        if symbol not in self.paper_trader.positions:
            logger.warning(f"No position for {symbol}")
            return
        
        try:
            exit_price = float(input(f"Exit price for {symbol}: ₹"))
            self.simulate_position_exit(symbol, exit_price)
        except ValueError:
            logger.error("Invalid price")
    
    def run_interactive(self):
        """Run interactive trading mode"""
        
        while True:
            try:
                choice = self.display_menu()
                
                if choice == '1':
                    self.run_morning_scan()
                
                elif choice == '2':
                    self.analyze_stock()
                
                elif choice == '3':
                    self.simulate_exit()
                
                elif choice == '4':
                    self.dashboard.display_portfolio_summary()
                
                elif choice == '5':
                    current_prices = {}  # Would fetch real prices here
                    self.dashboard.display_open_positions(current_prices)
                
                elif choice == '6':
                    self.dashboard.display_recent_trades()
                
                elif choice == '7':
                    self.dashboard.display_performance_metrics()
                
                elif choice == '8':
                    self.paper_trader.export_trades_to_csv()
                    logger.info("✓ Trade history exported")
                
                elif choice == '9':
                    self.show_settings()
                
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
        print(f"Capital: ₹{self.paper_trader.initial_capital:,.0f}")
        print(f"Daily Trades Limit: {self.paper_trader.max_daily_trades}")
        print(f"Current Cash: ₹{self.paper_trader.cash:,.0f}")
        print(f"Mode: PAPER (SIMULATED)")
        print(f"{'='*80}\n")


def main():
    """Main entry point"""
    
    try:
        runner = PaperTradingRunner()
        runner.run_interactive()
    
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
