"""
PAPER TRADING SIMULATOR
Simulates trading without executing real orders on brokers

Features:
- Portfolio management (buy/sell positions)
- Real-time P&L tracking
- Order execution simulation
- Trade history and analytics
- Performance metrics (win rate, drawdown, etc.)
- Cash management
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class PaperTrader:
    """
    Production-grade paper trading simulator
    
    Tracks:
    - Portfolio and positions
    - Order execution
    - P&L by trade and daily
    - Performance metrics
    - Trade history
    """
    
    def __init__(self, initial_capital: float = 100000.0):
        """
        Initialize paper trader
        
        Args:
            initial_capital: Starting capital in rupees
        """
        self.initial_capital = float(initial_capital)
        self.cash = float(initial_capital)
        self.positions = {}  # {symbol: {'qty': int, 'entry_price': float, 'entry_time': datetime}}
        self.trade_history = []  # All executed trades
        self.daily_trades = []  # Today's trades
        self.trades_today = 0
        self.max_daily_trades = 3
        
        # Performance tracking
        self.closed_trades = []  # All closed trades with P&L
        self.daily_pnl = 0.0
        self.total_pnl = 0.0
        self.consecutive_losses = 0
        
        logger.info(f"✓ Paper Trader initialized with ₹{initial_capital:,.0f} capital")
    
    def get_portfolio_value(self, current_prices: Dict[str, float]) -> float:
        """
        Calculate total portfolio value (cash + positions)
        
        Args:
            current_prices: {symbol: current_price}
        
        Returns:
            Total portfolio value
        """
        position_value = sum(
            self.positions[symbol]['qty'] * current_prices.get(symbol, self.positions[symbol]['entry_price'])
            for symbol in self.positions
        )
        return self.cash + position_value
    
    def get_unrealized_pnl(self, current_prices: Dict[str, float]) -> Tuple[float, float]:
        """
        Calculate unrealized P&L (open positions)
        
        Returns:
            (total_unrealized_pnl, percentage)
        """
        unrealized = 0.0
        
        for symbol, position in self.positions.items():
            current_price = current_prices.get(symbol, position['entry_price'])
            pnl = (current_price - position['entry_price']) * position['qty']
            unrealized += pnl
        
        percentage = (unrealized / self.initial_capital * 100) if self.initial_capital > 0 else 0
        return unrealized, percentage
    
    def place_order(
        self,
        symbol: str,
        quantity: int,
        entry_price: float,
        stop_loss: float,
        target_price: float,
        signal: str = "BUY",
        timestamp: Optional[datetime] = None
    ) -> Dict:
        """
        Place a simulated order (BUY/SELL)
        
        Args:
            symbol: Stock symbol
            quantity: Number of shares
            entry_price: Entry price
            stop_loss: Stop loss price
            target_price: Target profit price
            signal: 'BUY' or 'SELL'
            timestamp: Order timestamp
        
        Returns:
            Order confirmation dict
        """
        
        if self.trades_today >= self.max_daily_trades:
            logger.warning(f"⚠ Daily trade limit ({self.max_daily_trades}) reached")
            return {'success': False, 'reason': 'Daily trade limit reached'}
        
        if timestamp is None:
            timestamp = datetime.now()
        
        order_cost = quantity * entry_price
        
        if signal == "BUY":
            # Check if we have enough cash
            if order_cost > self.cash:
                logger.warning(f"⚠ Insufficient cash. Need: ₹{order_cost:,.0f}, Have: ₹{self.cash:,.0f}")
                return {'success': False, 'reason': 'Insufficient cash'}
            
            # Execute BUY order
            self.cash -= order_cost
            
            if symbol in self.positions:
                # Add to existing position
                old_qty = self.positions[symbol]['qty']
                old_entry = self.positions[symbol]['entry_price']
                new_qty = old_qty + quantity
                new_entry = (old_entry * old_qty + entry_price * quantity) / new_qty
                self.positions[symbol] = {
                    'qty': new_qty,
                    'entry_price': new_entry,
                    'entry_time': timestamp,
                    'stop_loss': stop_loss,
                    'target': target_price
                }
            else:
                # New position
                self.positions[symbol] = {
                    'qty': quantity,
                    'entry_price': entry_price,
                    'entry_time': timestamp,
                    'stop_loss': stop_loss,
                    'target': target_price
                }
            
            action = "BUY"
            
        else:  # SELL
            # Check if we have the position
            if symbol not in self.positions or self.positions[symbol]['qty'] == 0:
                logger.warning(f"⚠ No position to sell for {symbol}")
                return {'success': False, 'reason': 'No position to sell'}
            
            # Execute SELL order (close position)
            position = self.positions[symbol]
            entry_price_orig = position['entry_price']
            qty_held = position['qty']
            
            # Calculate P&L for closed trade
            pnl = (entry_price - entry_price_orig) * qty_held
            pnl_percent = (pnl / (entry_price_orig * qty_held) * 100) if entry_price_orig > 0 else 0
            
            # Add to cash
            self.cash += entry_price * qty_held
            
            # Record closed trade
            closed_trade = {
                'symbol': symbol,
                'qty': qty_held,
                'entry_price': entry_price_orig,
                'exit_price': entry_price,
                'entry_time': position['entry_time'],
                'exit_time': timestamp,
                'pnl': pnl,
                'pnl_percent': pnl_percent,
                'days_held': (timestamp - position['entry_time']).days
            }
            self.closed_trades.append(closed_trade)
            
            # Update P&L tracking
            self.total_pnl += pnl
            self.daily_pnl += pnl
            
            if pnl < 0:
                self.consecutive_losses += 1
            else:
                self.consecutive_losses = 0
            
            # Close position
            del self.positions[symbol]
            action = "SELL"
        
        # Record trade
        trade = {
            'symbol': symbol,
            'action': action,
            'quantity': quantity,
            'price': entry_price,
            'stop_loss': stop_loss,
            'target': target_price,
            'timestamp': timestamp,
            'cash_after': self.cash
        }
        self.trade_history.append(trade)
        self.daily_trades.append(trade)
        self.trades_today += 1
        
        logger.info(f"✓ Paper trade executed: {action} {quantity} x {symbol} @ ₹{entry_price:.2f}")
        
        return {
            'success': True,
            'symbol': symbol,
            'action': action,
            'quantity': quantity,
            'price': entry_price,
            'stop_loss': stop_loss,
            'target': target_price,
            'timestamp': timestamp
        }
    
    def update_position_price(self, symbol: str, current_price: float) -> Optional[Dict]:
        """
        Update position with current market price
        
        Returns:
            Position P&L info or None if position doesn't exist
        """
        if symbol not in self.positions:
            return None
        
        position = self.positions[symbol]
        entry_price = position['entry_price']
        qty = position['qty']
        
        unrealized_pnl = (current_price - entry_price) * qty
        unrealized_pnl_percent = (unrealized_pnl / (entry_price * qty) * 100) if entry_price > 0 else 0
        
        return {
            'symbol': symbol,
            'qty': qty,
            'entry_price': entry_price,
            'current_price': current_price,
            'unrealized_pnl': unrealized_pnl,
            'unrealized_pnl_percent': unrealized_pnl_percent,
            'entry_time': position['entry_time'],
            'current_value': current_price * qty
        }
    
    def check_stop_loss(self, symbol: str, current_price: float) -> bool:
        """
        Check if stop loss should be triggered
        
        Returns:
            True if SL hit, False otherwise
        """
        if symbol not in self.positions:
            return False
        
        position = self.positions[symbol]
        stop_loss = position.get('stop_loss', 0)
        
        if stop_loss > 0 and current_price <= stop_loss:
            logger.warning(f"⚠ Stop loss hit for {symbol} at ₹{current_price:.2f}")
            return True
        
        return False
    
    def check_target(self, symbol: str, current_price: float) -> bool:
        """
        Check if target is reached
        
        Returns:
            True if target hit, False otherwise
        """
        if symbol not in self.positions:
            return False
        
        position = self.positions[symbol]
        target = position.get('target', float('inf'))
        
        if current_price >= target:
            logger.info(f"🎯 Target reached for {symbol} at ₹{current_price:.2f}")
            return True
        
        return False
    
    def reset_daily_stats(self):
        """Reset daily trade counters"""
        self.daily_trades = []
        self.trades_today = 0
        self.daily_pnl = 0.0
        logger.info("Daily stats reset")
    
    def get_performance_summary(self, current_prices: Optional[Dict[str, float]] = None) -> Dict:
        """
        Get comprehensive performance metrics
        
        Returns:
            Performance summary dict
        """
        
        if current_prices is None:
            current_prices = {
                symbol: pos['entry_price']
                for symbol, pos in self.positions.items()
            }
        
        portfolio_value = self.get_portfolio_value(current_prices)
        unrealized_pnl, unrealized_percent = self.get_unrealized_pnl(current_prices)
        
        # Closed trades metrics
        winning_trades = [t for t in self.closed_trades if t['pnl'] > 0]
        losing_trades = [t for t in self.closed_trades if t['pnl'] < 0]
        
        win_rate = (len(winning_trades) / len(self.closed_trades) * 100) if self.closed_trades else 0
        total_wins = sum(t['pnl'] for t in winning_trades)
        total_losses = sum(t['pnl'] for t in losing_trades)
        
        # Calculate drawdown
        cumulative_pnl = [0]
        for trade in self.closed_trades:
            cumulative_pnl.append(cumulative_pnl[-1] + trade['pnl'])
        
        max_pnl = max(cumulative_pnl) if cumulative_pnl else 0
        max_drawdown = min(cumulative_pnl) - max_pnl if cumulative_pnl else 0
        
        return {
            'capital': self.initial_capital,
            'cash': self.cash,
            'position_value': portfolio_value - self.cash,
            'portfolio_value': portfolio_value,
            'total_return_pnl': self.total_pnl,
            'total_return_percent': (self.total_pnl / self.initial_capital * 100) if self.initial_capital > 0 else 0,
            'unrealized_pnl': unrealized_pnl,
            'unrealized_percent': unrealized_percent,
            'daily_pnl': self.daily_pnl,
            
            # Trade statistics
            'total_trades': len(self.closed_trades),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'total_wins': total_wins,
            'total_losses': total_losses,
            'avg_win': (total_wins / len(winning_trades)) if winning_trades else 0,
            'avg_loss': (total_losses / len(losing_trades)) if losing_trades else 0,
            
            # Risk metrics
            'max_drawdown': max_drawdown,
            'consecutive_losses': self.consecutive_losses,
            'open_positions': len(self.positions),
            
            # Today's stats
            'trades_today': self.trades_today,
            'max_daily_trades': self.max_daily_trades
        }
    
    def export_trades_to_csv(self, filename: str = "paper_trades.csv"):
        """Export trade history to CSV"""
        try:
            df = pd.DataFrame(self.closed_trades)
            df.to_csv(filename, index=False)
            logger.info(f"✓ Trade history exported to {filename}")
        except Exception as e:
            logger.error(f"Error exporting trades: {e}")
    
    def save_state(self, filename: str = "paper_trader_state.json"):
        """Save paper trader state to JSON"""
        try:
            state = {
                'initial_capital': self.initial_capital,
                'cash': self.cash,
                'positions': self.positions,
                'trade_history': self.trade_history,
                'closed_trades': self.closed_trades,
                'total_pnl': self.total_pnl,
                'daily_pnl': self.daily_pnl,
                'timestamp': datetime.now().isoformat()
            }
            with open(filename, 'w') as f:
                json.dump(state, f, indent=2, default=str)
            logger.info(f"✓ Paper trader state saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving state: {e}")
    
    def load_state(self, filename: str = "paper_trader_state.json"):
        """Load paper trader state from JSON"""
        try:
            with open(filename, 'r') as f:
                state = json.load(f)
            
            self.initial_capital = state.get('initial_capital', self.initial_capital)
            self.cash = state.get('cash', self.cash)
            self.positions = state.get('positions', {})
            self.trade_history = state.get('trade_history', [])
            self.closed_trades = state.get('closed_trades', [])
            self.total_pnl = state.get('total_pnl', 0.0)
            self.daily_pnl = state.get('daily_pnl', 0.0)
            
            logger.info(f"✓ Paper trader state loaded from {filename}")
        except Exception as e:
            logger.error(f"Error loading state: {e}")
