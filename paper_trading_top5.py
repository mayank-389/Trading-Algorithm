"""
LIVE PAPER TRADING - TOP 5 STOCKS
Simulate live trading with real-time market data
"""

import pandas as pd
import json
import yfinance as yf
import numpy as np
from datetime import datetime, timedelta
from training_signal_generator import TrainingSignalGenerator

class PaperTradingSimulator:
    def __init__(self, initial_capital=100000, risk_pct=2):
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.risk_pct = risk_pct
        self.positions = {}  # {symbol: {entry_price, shares, entry_date, ...}}
        self.trades_log = []
        self.signal_gen = TrainingSignalGenerator()
        self.equity_curve = [initial_capital]
    
    def fetch_current_data(self, symbol, days=365):
        """Fetch current market data"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            df = yf.download(f"{symbol}.NS", start=start_date, end=end_date, progress=False)
            
            if isinstance(df.columns, pd.MultiIndex):
                df = df.copy()
                df.columns = df.columns.get_level_values(0)
            
            df = df[~df.index.duplicated(keep='first')]
            df = df.dropna()
            
            return df if len(df) > 50 else None
        except:
            return None
    
    def check_signal(self, symbol, df):
        """Check if signal is triggered"""
        if df is None or len(df) < 20:
            return None
        
        try:
            result = self.signal_gen.generate_signal(df)
            return result if result['signal'] == 'BUY' else None
        except:
            return None
    
    def calculate_position_size(self, current_price, stop_loss):
        """Calculate position size based on risk"""
        risk_amount = self.capital * (self.risk_pct / 100)
        stop_loss_pct = abs((current_price - stop_loss) / current_price)
        shares = int(risk_amount / (current_price * stop_loss_pct)) if stop_loss_pct > 0 else 0
        return max(1, min(shares, int(self.capital / (current_price * 1.5))))
    
    def check_exits(self, current_prices):
        """Check if positions hit targets or stops"""
        closed_positions = []
        
        for symbol in list(self.positions.keys()):
            position = self.positions[symbol]
            current_price = current_prices.get(symbol)
            
            if current_price is None:
                continue
            
            entry_price = position['entry_price']
            target = position['target']
            stop_loss = position['stop_loss']
            shares = position['shares']
            
            # Check exits
            if current_price >= target:  # Target hit
                profit = (current_price - entry_price) * shares
                self.capital += entry_price * shares + profit
                closed_positions.append({
                    'symbol': symbol,
                    'action': 'exit_target',
                    'exit_price': current_price,
                    'profit': profit,
                    'profit_pct': (current_price - entry_price) / entry_price * 100,
                    'entry_date': position['entry_date'],
                    'exit_date': datetime.now().strftime('%Y-%m-%d'),
                    'hold_days': (datetime.now().date() - pd.to_datetime(position['entry_date']).date()).days
                })
                del self.positions[symbol]
            
            elif current_price <= stop_loss:  # Stop loss hit
                loss = (current_price - entry_price) * shares
                self.capital += entry_price * shares + loss
                closed_positions.append({
                    'symbol': symbol,
                    'action': 'exit_stoploss',
                    'exit_price': current_price,
                    'profit': loss,
                    'profit_pct': (current_price - entry_price) / entry_price * 100,
                    'entry_date': position['entry_date'],
                    'exit_date': datetime.now().strftime('%Y-%m-%d'),
                    'hold_days': (datetime.now().date() - pd.to_datetime(position['entry_date']).date()).days
                })
                del self.positions[symbol]
        
        return closed_positions
    
    def simulate_paper_trading(self, symbols, days=90):
        """Simulate paper trading for N days"""
        print(f"\nSimulating paper trading for {len(symbols)} stocks...")
        print("-" * 80)
        
        # Fetch initial data
        stock_data = {}
        for symbol in symbols:
            df = self.fetch_current_data(symbol, days=365)
            stock_data[symbol] = df
        
        # Get current prices
        current_prices = {}
        for symbol in symbols:
            try:
                data = yf.download(f"{symbol}.NS", period='1d', progress=False)
                if isinstance(data['Close'], pd.Series):
                    current_prices[symbol] = float(data['Close'].iloc[-1])
                else:
                    current_prices[symbol] = float(data['Close'].values[-1])
            except:
                current_prices[symbol] = None
        
        # Check for new signals
        for symbol in symbols:
            if symbol in self.positions:
                continue  # Already in position
            
            df = stock_data[symbol]
            signal = self.check_signal(symbol, df)
            current_price = current_prices[symbol]
            
            if signal is not None and current_price is not None:
                # Open position
                position_size = self.calculate_position_size(current_price, signal['stop_loss'])
                position_cost = current_price * position_size
                
                if position_cost <= self.capital:
                    self.positions[symbol] = {
                        'entry_price': signal['entry_price'],
                        'shares': position_size,
                        'target': signal['target'],
                        'stop_loss': signal['stop_loss'],
                        'entry_date': datetime.now().strftime('%Y-%m-%d'),
                        'confidence': signal['confidence']
                    }
                    self.capital -= position_cost
                    
                    print(f"📈 ENTRY: {symbol:12} | Price: ₹{current_price:8.2f} | Shares: {position_size:4d} | Target: ₹{signal['target']:8.2f} | Stop: ₹{signal['stop_loss']:8.2f}")
        
        # Check exits
        closed_trades = self.check_exits(current_prices)
        for trade in closed_trades:
            if trade['action'] == 'exit_target':
                print(f"✅ TARGET: {trade['symbol']:12} | Profit: ₹{trade['profit']:8.0f} ({trade['profit_pct']:+6.2f}%) | Days: {trade['hold_days']}")
            else:
                print(f"❌ STOP:   {trade['symbol']:12} | Loss: ₹{trade['profit']:8.0f} ({trade['profit_pct']:+6.2f}%) | Days: {trade['hold_days']}")
            self.trades_log.append(trade)
        
        # Update equity
        self.equity_curve.append(self.capital + sum(p['entry_price'] * p['shares'] * 1.5 for p in self.positions.values()))
        
        return self.positions, closed_trades
    
    def print_summary(self):
        """Print trading summary"""
        print("\n" + "="*80)
        print("PAPER TRADING SUMMARY")
        print("="*80)
        
        print(f"\nPortfolio Status:")
        print(f"  Initial Capital: ₹{self.initial_capital:,.0f}")
        print(f"  Current Capital: ₹{self.capital:,.0f}")
        print(f"  Open Positions: {len(self.positions)}")
        
        if self.trades_log:
            wins = [t for t in self.trades_log if t['profit'] > 0]
            losses = [t for t in self.trades_log if t['profit'] < 0]
            
            print(f"\nTrades Executed:")
            print(f"  Closed Trades: {len(self.trades_log)}")
            print(f"  Winning Trades: {len(wins)}")
            print(f"  Losing Trades: {len(losses)}")
            
            if len(self.trades_log) > 0:
                win_rate = len(wins) / len(self.trades_log) * 100
                total_profit = sum(t['profit'] for t in self.trades_log)
                avg_profit = total_profit / len(self.trades_log)
                
                print(f"  Win Rate: {win_rate:.1f}%")
                print(f"  Total P&L: ₹{total_profit:,.0f}")
                print(f"  Avg Profit per Trade: ₹{avg_profit:,.0f}")
        
        if self.positions:
            print(f"\nOpen Positions:")
            for symbol, pos in self.positions.items():
                unrealized_pnl = (pos['entry_price'] - pos['entry_price']) * pos['shares']
                print(f"  {symbol:12} | {pos['shares']:4d} shares | Entry: ₹{pos['entry_price']:.2f} | Target: ₹{pos['target']:.2f}")
        
        print("="*80)

def main():
    print("\n" + "="*80)
    print("LIVE PAPER TRADING - TOP 5 STOCKS")
    print("="*80)
    
    # Top 5 stocks from large-scale training
    top_5_symbols = ['MCX', 'SBIN', 'EICHERMOT', 'MARICO', 'NATIONALUM']
    
    print(f"\nSymbols: {', '.join(top_5_symbols)}")
    print(f"Initial Capital: ₹100,000")
    print(f"Risk per Trade: 2%")
    
    # Run simulation
    simulator = PaperTradingSimulator(initial_capital=100000, risk_pct=2)
    positions, closed_trades = simulator.simulate_paper_trading(top_5_symbols, days=30)
    
    # Print summary
    simulator.print_summary()
    
    # Save results
    output = {
        'timestamp': datetime.now().isoformat(),
        'symbols': top_5_symbols,
        'initial_capital': simulator.initial_capital,
        'current_capital': simulator.capital,
        'open_positions': len(positions),
        'closed_trades': len(simulator.trades_log),
        'trades_log': simulator.trades_log,
        'positions': {k: {**v, 'entry_date': str(v['entry_date'])} for k, v in positions.items()}
    }
    
    with open('paper_trading_top5_log.json', 'w') as f:
        json.dump(output, f, indent=2, default=str)
    
    print(f"\n✅ Trading log saved to paper_trading_top5_log.json")
    print("="*80)

if __name__ == '__main__':
    main()
