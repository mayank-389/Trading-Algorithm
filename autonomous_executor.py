"""
AUTONOMOUS TRADING EXECUTOR
Automatically executes trades, monitors positions, and exits based on signals

Features:
- Auto-execute entry signals
- Real-time position monitoring
- Auto-exit on stop loss
- Auto-exit on target profit
- Trailing stop implementation
- Trade logging and P&L tracking
"""

import logging
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from paper_trader import PaperTrader
from entry_exit_signals import EntryExitSignalGenerator

logger = logging.getLogger(__name__)


class AutonomousTradingExecutor:
    """
    Automatically executes trades and manages positions
    
    Features:
    - Auto-enter when signal is generated
    - Monitor positions in real-time
    - Exit on stop loss (automatic)
    - Exit on target (automatic)
    - Trailing stop management
    - Trade logging
    """
    
    def __init__(self, paper_trader: PaperTrader):
        """
        Initialize autonomous executor
        
        Args:
            paper_trader: PaperTrader instance for order execution
        """
        self.paper_trader = paper_trader
        self.signal_gen = EntryExitSignalGenerator()
        
        # Active trades being monitored
        self.monitored_trades = {}  # {symbol: trade_info}
        
        # Trade log
        self.trade_log = []
        
        # Settings
        self.auto_enter = True
        self.auto_exit = True
        self.use_trailing_stop = True
        self.trailing_stop_percent = 2.0
        
        logger.info("✓ Autonomous Trading Executor initialized")
    
    def execute_entry_signal(self, signal: Dict) -> bool:
        """
        Execute entry based on signal
        
        Automatically places the trade using paper trader
        
        Returns:
            True if executed, False otherwise
        """
        
        if not self.auto_enter:
            logger.warning("Auto-enter is disabled")
            return False
        
        try:
            symbol = signal['symbol']
            entry = signal['entry']['price']
            stop_loss = signal['stop_loss']['price']
            target = signal['target']['price']
            qty = signal['position']['quantity']
            confidence = signal.get('confidence', 50)
            
            logger.info(f"\n{'='*80}")
            logger.info(f"AUTO EXECUTING ENTRY: {symbol}")
            logger.info(f"{'='*80}")
            logger.info(f"Entry: ₹{entry:.2f}")
            logger.info(f"SL: ₹{stop_loss:.2f} | Target: ₹{target:.2f}")
            logger.info(f"Quantity: {qty} | Confidence: {confidence:.0f}%")
            
            # Place order through paper trader
            result = self.paper_trader.place_order(
                symbol=symbol,
                quantity=qty,
                entry_price=entry,
                stop_loss=stop_loss,
                target_price=target,
                signal='BUY',
                timestamp=pd.Timestamp.now()
            )
            
            if not result['success']:
                logger.error(f"❌ Trade execution failed: {result.get('reason')}")
                return False
            
            # Log the trade
            trade_info = {
                'symbol': symbol,
                'entry_time': datetime.now(),
                'entry_price': entry,
                'stop_loss': stop_loss,
                'target': target,
                'quantity': qty,
                'confidence': confidence,
                'highest_price': entry,
                'lowest_price': entry,
                'status': 'OPEN',
                'exit_time': None,
                'exit_price': None,
                'exit_reason': None,
                'pnl': None
            }
            
            self.monitored_trades[symbol] = trade_info
            
            # Log entry
            self.trade_log.append({
                'timestamp': datetime.now(),
                'symbol': symbol,
                'action': 'ENTRY',
                'price': entry,
                'quantity': qty,
                'stop_loss': stop_loss,
                'target': target
            })
            
            logger.info(f"✅ Trade executed successfully for {symbol}")
            logger.info(f"{'='*80}\n")
            
            return True
        
        except Exception as e:
            logger.error(f"Error executing entry signal: {e}")
            return False
    
    def check_exit_conditions(self, current_prices: Dict[str, float]) -> List[Tuple[str, float, str]]:
        """
        Check all monitored trades for exit conditions
        
        Returns:
            List of (symbol, exit_price, exit_reason) tuples
        """
        
        exits_to_execute = []
        
        for symbol, trade_info in self.monitored_trades.items():
            if trade_info['status'] != 'OPEN':
                continue
            
            current_price = current_prices.get(symbol)
            if current_price is None:
                continue
            
            entry_price = trade_info['entry_price']
            stop_loss = trade_info['stop_loss']
            target = trade_info['target']
            
            # Update high/low prices
            trade_info['highest_price'] = max(trade_info['highest_price'], current_price)
            trade_info['lowest_price'] = min(trade_info['lowest_price'], current_price)
            
            # Check stop loss
            if current_price <= stop_loss:
                logger.warning(f"🔴 STOP LOSS HIT: {symbol} at ₹{current_price:.2f}")
                exits_to_execute.append((symbol, current_price, 'STOP_LOSS'))
                continue
            
            # Check target
            if current_price >= target:
                logger.info(f"🟢 TARGET REACHED: {symbol} at ₹{current_price:.2f}")
                exits_to_execute.append((symbol, current_price, 'TARGET'))
                continue
            
            # Check trailing stop
            if self.use_trailing_stop:
                trail_sl = trade_info['highest_price'] * (1 - self.trailing_stop_percent / 100)
                if current_price <= trail_sl:
                    logger.info(f"🟡 TRAILING STOP: {symbol} at ₹{current_price:.2f}")
                    exits_to_execute.append((symbol, current_price, 'TRAILING_STOP'))
                    continue
        
        return exits_to_execute
    
    def execute_exit(self, symbol: str, exit_price: float, exit_reason: str) -> bool:
        """
        Execute exit for a position
        
        Args:
            symbol: Stock symbol
            exit_price: Price at which to exit
            exit_reason: Reason for exit (TARGET, STOP_LOSS, etc.)
        
        Returns:
            True if executed, False otherwise
        """
        
        if not self.auto_exit:
            logger.warning(f"Auto-exit is disabled for {symbol}")
            return False
        
        try:
            if symbol not in self.monitored_trades:
                logger.warning(f"No monitored trade for {symbol}")
                return False
            
            trade_info = self.monitored_trades[symbol]
            
            if trade_info['status'] != 'OPEN':
                logger.warning(f"Trade for {symbol} is not open")
                return False
            
            # Execute exit through paper trader
            result = self.paper_trader.place_order(
                symbol=symbol,
                quantity=trade_info['quantity'],
                entry_price=exit_price,
                stop_loss=0,
                target_price=0,
                signal='SELL',
                timestamp=pd.Timestamp.now()
            )
            
            if not result['success']:
                logger.error(f"Exit execution failed for {symbol}: {result.get('reason')}")
                return False
            
            # Update trade info
            trade_info['exit_time'] = datetime.now()
            trade_info['exit_price'] = exit_price
            trade_info['exit_reason'] = exit_reason
            trade_info['status'] = 'CLOSED'
            
            # Calculate P&L
            entry_price = trade_info['entry_price']
            quantity = trade_info['quantity']
            pnl = (exit_price - entry_price) * quantity
            pnl_percent = (pnl / (entry_price * quantity)) * 100
            
            trade_info['pnl'] = pnl
            trade_info['pnl_percent'] = pnl_percent
            
            # Log exit
            self.trade_log.append({
                'timestamp': datetime.now(),
                'symbol': symbol,
                'action': 'EXIT',
                'price': exit_price,
                'quantity': quantity,
                'pnl': pnl,
                'pnl_percent': pnl_percent,
                'reason': exit_reason
            })
            
            # Display exit summary
            logger.info(f"\n{'='*80}")
            logger.info(f"TRADE CLOSED: {symbol}")
            logger.info(f"{'='*80}")
            logger.info(f"Entry:        ₹{entry_price:.2f}")
            logger.info(f"Exit:         ₹{exit_price:.2f}")
            logger.info(f"P&L:          ₹{pnl:.0f} ({pnl_percent:.2f}%)")
            logger.info(f"Reason:       {exit_reason}")
            logger.info(f"Duration:     {(trade_info['exit_time'] - trade_info['entry_time']).seconds // 60} min")
            logger.info(f"{'='*80}\n")
            
            return True
        
        except Exception as e:
            logger.error(f"Error executing exit for {symbol}: {e}")
            return False
    
    def process_cycle(self, current_prices: Dict[str, float]) -> Dict:
        """
        Run one monitoring cycle
        
        Checks all open positions for exit conditions
        
        Returns:
            Cycle summary
        """
        
        summary = {
            'timestamp': datetime.now(),
            'monitored_positions': len([t for t in self.monitored_trades.values() if t['status'] == 'OPEN']),
            'exits_executed': 0,
            'exits': []
        }
        
        # Check exit conditions
        exits = self.check_exit_conditions(current_prices)
        
        # Execute exits
        for symbol, exit_price, exit_reason in exits:
            if self.execute_exit(symbol, exit_price, exit_reason):
                summary['exits_executed'] += 1
                summary['exits'].append({'symbol': symbol, 'reason': exit_reason})
        
        return summary
    
    def get_open_positions(self) -> List[Dict]:
        """Get all open positions"""
        return [t for t in self.monitored_trades.values() if t['status'] == 'OPEN']
    
    def get_closed_trades(self) -> List[Dict]:
        """Get all closed trades with P&L"""
        return [t for t in self.monitored_trades.values() if t['status'] == 'CLOSED']
    
    def get_performance_summary(self) -> Dict:
        """Get trading performance from executed trades"""
        
        closed = self.get_closed_trades()
        
        if not closed:
            return {
                'trades_executed': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'avg_pnl': 0,
                'best_trade': 0,
                'worst_trade': 0
            }
        
        pnls = [t['pnl'] for t in closed]
        winners = [t for t in closed if t['pnl'] > 0]
        losers = [t for t in closed if t['pnl'] < 0]
        
        return {
            'trades_executed': len(closed),
            'winning_trades': len(winners),
            'losing_trades': len(losers),
            'win_rate': (len(winners) / len(closed) * 100) if closed else 0,
            'total_pnl': sum(pnls),
            'avg_pnl': sum(pnls) / len(pnls) if pnls else 0,
            'best_trade': max(pnls) if pnls else 0,
            'worst_trade': min(pnls) if pnls else 0,
            'profit_factor': (sum(t['pnl'] for t in winners) / abs(sum(t['pnl'] for t in losers))) if losers and sum(t['pnl'] for t in losers) != 0 else 0
        }
    
    def display_open_positions(self):
        """Display all open positions"""
        
        open_pos = self.get_open_positions()
        
        if not open_pos:
            print("\nNo open positions\n")
            return
        
        print(f"\n{'='*80}")
        print(f"OPEN POSITIONS ({len(open_pos)})")
        print(f"{'='*80}\n")
        
        print(f"{'Symbol':<10} {'Entry':<10} {'SL':<10} {'Target':<10} {'High':<10} {'Status':<10}")
        print(f"{'-'*80}")
        
        for trade in open_pos:
            print(f"{trade['symbol']:<10} ₹{trade['entry_price']:<9.2f} ₹{trade['stop_loss']:<9.2f} ₹{trade['target']:<9.2f} ₹{trade['highest_price']:<9.2f} {trade['status']:<10}")
        
        print(f"\n{'='*80}\n")
    
    def display_trade_log(self, limit: int = 20):
        """Display trade log"""
        
        if not self.trade_log:
            print("\nNo trades logged\n")
            return
        
        print(f"\n{'='*80}")
        print(f"TRADE LOG (Last {min(limit, len(self.trade_log))} trades)")
        print(f"{'='*80}\n")
        
        for log in self.trade_log[-limit:]:
            if log['action'] == 'ENTRY':
                print(f"{log['timestamp'].strftime('%H:%M:%S')} | ENTRY  {log['symbol']:8s} @ ₹{log['price']:8.2f} | Q:{log['quantity']:<3} SL:₹{log['stop_loss']:7.2f}")
            else:
                pnl_str = f"P&L:₹{log['pnl']:7.0f}({log['pnl_percent']:+6.2f}%)"
                print(f"{log['timestamp'].strftime('%H:%M:%S')} | EXIT   {log['symbol']:8s} @ ₹{log['price']:8.2f} | {log['reason']:<15s} {pnl_str}")
        
        print(f"\n{'='*80}\n")
    
    def display_performance(self):
        """Display performance summary"""
        
        perf = self.get_performance_summary()
        
        print(f"\n{'='*80}")
        print(f"AUTONOMOUS TRADING PERFORMANCE")
        print(f"{'='*80}\n")
        
        print(f"Trades Executed:  {perf['trades_executed']}")
        print(f"Winning Trades:   {perf['winning_trades']}")
        print(f"Losing Trades:    {perf['losing_trades']}")
        print(f"Win Rate:         {perf['win_rate']:.1f}%")
        print(f"\nTotal P&L:        ₹{perf['total_pnl']:.0f}")
        print(f"Average P&L:      ₹{perf['avg_pnl']:.0f}")
        print(f"Best Trade:       ₹{perf['best_trade']:.0f}")
        print(f"Worst Trade:      ₹{perf['worst_trade']:.0f}")
        
        if perf['profit_factor'] > 0:
            print(f"Profit Factor:    {perf['profit_factor']:.2f}")
        
        print(f"\n{'='*80}\n")
