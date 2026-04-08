"""
PAPER TRADING DASHBOARD
Real-time performance monitoring for simulated trading
"""

import logging
from typing import Optional, Dict
import pandas as pd
from datetime import datetime
from paper_trader import PaperTrader

logger = logging.getLogger(__name__)


class PaperTradingDashboard:
    """Display and monitor paper trading performance"""
    
    def __init__(self, paper_trader: PaperTrader):
        """
        Initialize dashboard
        
        Args:
            paper_trader: PaperTrader instance to monitor
        """
        self.pt = paper_trader
    
    def display_portfolio_summary(self, current_prices: Optional[Dict[str, float]] = None):
        """Display portfolio summary"""
        
        if current_prices is None:
            current_prices = {}
        
        summary = self.pt.get_performance_summary(current_prices)
        
        print(f"\n{'='*80}")
        print(f"PAPER TRADING PORTFOLIO")
        print(f"{'='*80}\n")
        
        # Capital & Returns
        print("CAPITAL & RETURNS:")
        print(f"  Starting Capital:     ₹{summary['capital']:>12,.0f}")
        print(f"  Cash Available:       ₹{summary['cash']:>12,.0f}")
        print(f"  Position Value:       ₹{summary['position_value']:>12,.0f}")
        print(f"  Portfolio Value:      ₹{summary['portfolio_value']:>12,.0f}")
        print(f"\n  Total Return (P&L):   ₹{summary['total_return_pnl']:>12,.0f}")
        print(f"  Return %:             {summary['total_return_percent']:>12.2f}%")
        
        # Unrealized
        print(f"\n  Unrealized P&L:       ₹{summary['unrealized_pnl']:>12,.0f}")
        print(f"  Unrealized %:         {summary['unrealized_percent']:>12.2f}%")
        print(f"  Daily P&L:            ₹{summary['daily_pnl']:>12,.0f}")
        
        # Trade Statistics
        print(f"\n{'─'*80}")
        print("TRADE STATISTICS:")
        print(f"  Total Trades:         {summary['total_trades']:>12}")
        print(f"  Winning Trades:       {summary['winning_trades']:>12}")
        print(f"  Losing Trades:        {summary['losing_trades']:>12}")
        print(f"  Win Rate:             {summary['win_rate']:>12.1f}%")
        
        if summary['winning_trades'] > 0:
            print(f"  Avg Win:              ₹{summary['avg_win']:>12,.0f}")
            print(f"  Total Wins:           ₹{summary['total_wins']:>12,.0f}")
        
        if summary['losing_trades'] > 0:
            print(f"  Avg Loss:             ₹{summary['avg_loss']:>12,.0f}")
            print(f"  Total Losses:         ₹{summary['total_losses']:>12,.0f}")
        
        # Risk Metrics
        print(f"\n{'─'*80}")
        print("RISK METRICS:")
        print(f"  Max Drawdown:         ₹{summary['max_drawdown']:>12,.0f}")
        print(f"  Consecutive Losses:   {summary['consecutive_losses']:>12}")
        print(f"  Open Positions:       {summary['open_positions']:>12}")
        
        # Today's Activity
        print(f"\n{'─'*80}")
        print("TODAY'S ACTIVITY:")
        print(f"  Trades Today:         {summary['trades_today']:>12}/{summary['max_daily_trades']}")
        
        print(f"\n{'='*80}\n")
    
    def display_open_positions(self, current_prices: Dict[str, float]):
        """Display current open positions"""
        
        if not self.pt.positions:
            print("\nNo open positions\n")
            return
        
        print(f"\n{'='*80}")
        print(f"OPEN POSITIONS")
        print(f"{'='*80}\n")
        
        data = []
        for symbol, position in self.pt.positions.items():
            price_info = self.pt.update_position_price(symbol, current_prices.get(symbol, position['entry_price']))
            if price_info:
                data.append({
                    'Symbol': symbol,
                    'Entry': f"₹{price_info['entry_price']:.2f}",
                    'Current': f"₹{price_info['current_price']:.2f}",
                    'Qty': price_info['qty'],
                    'P&L': f"₹{price_info['unrealized_pnl']:.0f}",
                    'P&L %': f"{price_info['unrealized_pnl_percent']:.1f}%",
                    'Stop Loss': f"₹{position.get('stop_loss', 0):.2f}",
                    'Target': f"₹{position.get('target', 0):.2f}"
                })
        
        if data:
            df = pd.DataFrame(data)
            print(df.to_string(index=False))
        
        print(f"\n{'='*80}\n")
    
    def display_recent_trades(self, limit: int = 10):
        """Display recent closed trades"""
        
        if not self.pt.closed_trades:
            print("\nNo closed trades yet\n")
            return
        
        print(f"\n{'='*80}")
        print(f"RECENT TRADES (Last {min(limit, len(self.pt.closed_trades))} trades)")
        print(f"{'='*80}\n")
        
        trades = self.pt.closed_trades[-limit:]
        data = []
        
        for trade in trades:
            data.append({
                'Symbol': trade['symbol'],
                'Qty': trade['qty'],
                'Entry': f"₹{trade['entry_price']:.2f}",
                'Exit': f"₹{trade['exit_price']:.2f}",
                'P&L': f"₹{trade['pnl']:.0f}",
                'P&L %': f"{trade['pnl_percent']:.2f}%",
                'Days': trade.get('days_held', 0)
            })
        
        if data:
            df = pd.DataFrame(data)
            print(df.to_string(index=False))
        
        print(f"\n{'='*80}\n")
    
    def display_daily_summary(self):
        """Display today's trading summary"""
        
        print(f"\n{'='*80}")
        print(f"TODAY'S TRADING SUMMARY")
        print(f"{'='*80}\n")
        
        print(f"Trades Today:        {self.pt.trades_today}/{self.pt.max_daily_trades}")
        print(f"Daily P&L:           ₹{self.pt.daily_pnl:,.0f}")
        
        daily_trades = self.pt.daily_trades
        if daily_trades:
            print(f"\nToday's Trades:")
            for i, trade in enumerate(daily_trades, 1):
                print(f"\n  {i}. {trade['action']} {trade['quantity']} x {trade['symbol']}")
                print(f"     Price:   ₹{trade['price']:.2f}")
                print(f"     SL:      ₹{trade['stop_loss']:.2f}")
                print(f"     Target:  ₹{trade['target']:.2f}")
                print(f"     Time:    {trade['timestamp']}")
        
        print(f"\n{'='*80}\n")
    
    def display_performance_metrics(self):
        """Display key performance metrics"""
        
        summary = self.pt.get_performance_summary()
        
        print(f"\n{'='*80}")
        print(f"KEY PERFORMANCE METRICS")
        print(f"{'='*80}\n")
        
        # Calculate additional metrics
        if summary['total_trades'] > 0:
            profit_factor = abs(summary['total_wins'] / summary['total_losses']) if summary['total_losses'] != 0 else float('inf')
            
            print(f"Win Rate:            {summary['win_rate']:.1f}%")
            print(f"Profit Factor:       {profit_factor:.2f}")
            print(f"Total Return:        {summary['total_return_percent']:.2f}%")
            
            if summary['winning_trades'] > 0 and summary['losing_trades'] > 0:
                avg_win = summary['total_wins'] / summary['winning_trades']
                avg_loss = abs(summary['total_losses'] / summary['losing_trades'])
                payoff_ratio = avg_win / avg_loss if avg_loss > 0 else 0
                print(f"Payoff Ratio:        {payoff_ratio:.2f}")
            
            print(f"Max Drawdown:        ₹{summary['max_drawdown']:.0f}")
            
            # Expectancy
            if summary['total_trades'] > 0:
                expectancy = summary['total_return_pnl'] / summary['total_trades']
                print(f"Expectancy Per Trade: ₹{expectancy:.0f}")
        
        print(f"\n{'='*80}\n")
    
    def display_full_dashboard(self, current_prices: Optional[Dict[str, float]] = None):
        """Display complete dashboard"""
        
        self.display_portfolio_summary(current_prices)
        
        if current_prices:
            self.display_open_positions(current_prices)
        
        self.display_recent_trades()
        self.display_daily_summary()
        self.display_performance_metrics()
