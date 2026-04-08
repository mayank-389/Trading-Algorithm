"""
ENTRY/EXIT SIGNAL GENERATOR
Provides clear BUY/SELL signals with entry & exit recommendations

Features:
- Entry point identification
- Stop loss calculation
- Target price calculation
- Exit trigger points
- Risk/reward assessment
- Confidence scoring
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


class EntryExitSignalGenerator:
    """
    Generates entry and exit signals for precise trading
    
    Determines:
    - WHEN to enter (with price level)
    - WHERE to put stop loss
    - WHERE to place target
    - WHEN to exit (with multiple exit strategies)
    """
    
    def __init__(self):
        """Initialize signal generator"""
        logger.info("✓ Entry/Exit Signal Generator initialized")
    
    def calculate_support_resistance(self, df: pd.DataFrame, lookback: int = 20) -> Tuple[float, float]:
        """
        Calculate support and resistance levels
        
        Returns:
            (support_level, resistance_level)
        """
        try:
            high = df['high'].rolling(lookback).max().iloc[-1]
            low = df['low'].rolling(lookback).min().iloc[-1]
            return low, high
        except:
            return None, None
    
    def calculate_entry_price(self, df: pd.DataFrame, signal_type: str = 'BUY') -> Dict:
        """
        Calculate optimal entry price
        
        For BUY:
        - Pullback to support
        - Breakout above resistance
        - Retest of trend
        
        Args:
            df: OHLCV DataFrame
            signal_type: 'BUY' or 'SELL'
        
        Returns:
            Entry recommendation dict
        """
        
        try:
            close = df['close']
            high = df['high']
            low = df['low']
            current = close.iloc[-1]
            
            entry_data = {}
            
            if signal_type == 'BUY':
                # Support/Resistance
                support, resistance = self.calculate_support_resistance(df)
                
                # Entry strategies for BUY
                
                # Strategy 1: Pullback to support
                pullback_entry = support
                distance_to_support = (current - support) / current * 100
                
                # Strategy 2: Breakout above recent resistance
                breakout_entry = resistance * 1.005  # Slightly above resistance
                
                # Strategy 3: Current price with slight pullback
                ma20 = close.rolling(20).mean().iloc[-1]
                current_vs_ma = (current - ma20) / ma20 * 100
                
                if current_vs_ma < 2:  # Within 2% of MA20 (good entry)
                    recommended_entry = current
                    entry_data['strategy'] = 'CURRENT_PRICE (Near MA20)'
                    entry_data['reason'] = 'Stock is at moving average support'
                    entry_data['confidence'] = 'HIGH'
                
                elif distance_to_support < 5:  # Close to support
                    recommended_entry = support * 1.002  # Slightly above support
                    entry_data['strategy'] = 'PULLBACK_TO_SUPPORT'
                    entry_data['reason'] = f'Price near support at ₹{support:.2f}'
                    entry_data['confidence'] = 'HIGH'
                
                else:  # Wait for pullback
                    recommended_entry = support * 1.01
                    entry_data['strategy'] = 'WAIT_FOR_PULLBACK'
                    entry_data['reason'] = f'Price away from support. Recommend entry at ₹{recommended_entry:.2f}'
                    entry_data['confidence'] = 'MEDIUM'
                
                entry_data['entry_price'] = recommended_entry
                entry_data['current_price'] = current
                entry_data['support'] = support
                entry_data['resistance'] = resistance
                entry_data['distance_to_entry'] = (current - recommended_entry) / recommended_entry * 100
                
            else:  # SELL
                # For SELL, entry is above resistance
                support, resistance = self.calculate_support_resistance(df)
                
                recommended_entry = resistance * 1.01  # Slightly above resistance
                entry_data['strategy'] = 'BREAKOUT_ABOVE_RESISTANCE'
                entry_data['reason'] = f'Sell when price breaks above resistance at ₹{resistance:.2f}'
                entry_data['entry_price'] = recommended_entry
                entry_data['confidence'] = 'MEDIUM'
                entry_data['support'] = support
                entry_data['resistance'] = resistance
            
            return entry_data
        
        except Exception as e:
            logger.error(f"Error calculating entry price: {e}")
            return {}
    
    def calculate_stop_loss(self, entry_price: float, df: pd.DataFrame, signal_type: str = 'BUY') -> Dict:
        """
        Calculate stop loss level using multiple methods
        
        Methods:
        1. Fixed percentage (2-3% risk)
        2. Support level (for BUY)
        3. Swing low (recent low point)
        4. ATR-based (volatility adjusted)
        """
        
        try:
            close = df['close']
            high = df['high']
            low = df['low']
            
            sl_data = {}
            
            if signal_type == 'BUY':
                # Method 1: Fixed percentage
                fixed_sl = entry_price * 0.98  # 2% below entry
                
                # Method 2: Support level
                support, _ = self.calculate_support_resistance(df)
                support_sl = support * 0.995  # Just below support
                
                # Method 3: Swing low
                swing_low = low.rolling(20).min().iloc[-1]
                swing_sl = swing_low * 0.99
                
                # Method 4: ATR-based (volatility)
                tr = pd.concat([
                    high - low,
                    abs(high - close.shift()),
                    abs(low - close.shift())
                ], axis=1).max(axis=1)
                atr = tr.rolling(14).mean().iloc[-1]
                atr_sl = entry_price - (atr * 1.5)
                
                # Use the tightest SL (highest price)
                recommended_sl = max(fixed_sl, support_sl, swing_sl, atr_sl)
                
                sl_data['stop_loss'] = recommended_sl
                sl_data['risk_percent'] = (entry_price - recommended_sl) / entry_price * 100
                sl_data['method'] = 'SUPPORT_LEVEL'
                sl_data['fixed_sl'] = fixed_sl
                sl_data['support_sl'] = support_sl
                sl_data['swing_sl'] = swing_sl
                sl_data['atr_sl'] = atr_sl
            
            else:  # SELL
                # Reverse logic
                fixed_sl = entry_price * 1.02  # 2% above entry
                sl_data['stop_loss'] = fixed_sl
                sl_data['risk_percent'] = 2.0
            
            return sl_data
        
        except Exception as e:
            logger.error(f"Error calculating stop loss: {e}")
            return {'stop_loss': entry_price * 0.98}
    
    def calculate_target_price(self, entry_price: float, stop_loss: float, df: pd.DataFrame, 
                               signal_type: str = 'BUY', risk_reward_ratio: float = 3.0) -> Dict:
        """
        Calculate target price using multiple methods
        
        Methods:
        1. Risk/Reward ratio (3:1 default)
        2. Resistance level
        3. Previous high/low
        4. Percentage gain
        5. Fib levels
        """
        
        try:
            risk = entry_price - stop_loss
            current = df['close'].iloc[-1]
            high = df['high']
            low = df['low']
            close = df['close']
            
            target_data = {}
            
            if signal_type == 'BUY':
                # Method 1: Risk/Reward ratio
                rr_target = entry_price + (risk * risk_reward_ratio)
                
                # Method 2: Resistance level
                _, resistance = self.calculate_support_resistance(df)
                
                # Method 3: Previous high
                prev_high = high.rolling(30).max().iloc[-1]
                
                # Method 4: Percentage gain (3-5%)
                percent_target = entry_price * 1.03  # 3% gain
                
                # Method 5: Fibonacci retracement (from support to recent high)
                support, _ = self.calculate_support_resistance(df)
                swing_high = high.rolling(60).max().iloc[-1]
                swing_range = swing_high - support
                
                fib_level_1 = support + (swing_range * 0.618)  # 61.8% Fib
                fib_level_2 = support + (swing_range * 0.5)    # 50% Fib
                
                # Use highest target that makes sense
                targets = [rr_target, resistance, prev_high, percent_target, fib_level_1]
                recommended_target = max([t for t in targets if t is not None and t > entry_price])
                
                target_data['target_price'] = recommended_target
                target_data['rr_ratio'] = (recommended_target - entry_price) / risk if risk > 0 else 0
                target_data['target_percent'] = (recommended_target - entry_price) / entry_price * 100
                target_data['resistance'] = resistance
                target_data['prev_high'] = prev_high
                target_data['fib_618'] = fib_level_1
                
            else:  # SELL
                # Reverse logic
                risk = stop_loss - entry_price
                target_data['target_price'] = entry_price - (risk * risk_reward_ratio)
                target_data['target_percent'] = -(target_data['target_price'] - entry_price) / entry_price * 100
            
            return target_data
        
        except Exception as e:
            logger.error(f"Error calculating target: {e}")
            return {}
    
    def generate_entry_exit_signal(self, symbol: str, df: pd.DataFrame, signal_type: str = 'BUY',
                                  confidence: float = 0) -> Dict:
        """
        Generate complete entry/exit signal with recommendations
        
        Returns:
            Complete trading plan with entry, stop loss, targets, exit strategies
        """
        
        try:
            # Calculate entry
            entry_data = self.calculate_entry_price(df, signal_type)
            entry_price = entry_data.get('entry_price', df['close'].iloc[-1])
            
            # Calculate stop loss
            sl_data = self.calculate_stop_loss(entry_price, df, signal_type)
            stop_loss = sl_data.get('stop_loss', entry_price * 0.98)
            
            # Calculate target
            target_data = self.calculate_target_price(entry_price, stop_loss, df, signal_type)
            target_price = target_data.get('target_price', entry_price * 1.05)
            
            # Calculate quantity
            current_price = df['close'].iloc[-1]
            risk_per_trade = 1000  # ₹1000 risk per trade
            risk = entry_price - stop_loss
            quantity = int(risk_per_trade / risk) if risk > 0 else 10
            
            # Build signal
            signal = {
                'symbol': symbol,
                'signal_type': signal_type,
                'confidence': confidence,
                'timestamp': datetime.now(),
                
                # Entry
                'entry': {
                    'price': entry_price,
                    'strategy': entry_data.get('strategy', 'UNKNOWN'),
                    'reason': entry_data.get('reason', ''),
                    'distance_to_entry': entry_data.get('distance_to_entry', 0),
                    'current_price': entry_data.get('current_price', current_price),
                },
                
                # Stop Loss
                'stop_loss': {
                    'price': stop_loss,
                    'risk_amount': entry_price - stop_loss,
                    'risk_percent': sl_data.get('risk_percent', 2.0),
                    'method': sl_data.get('method', 'FIXED'),
                },
                
                # Target
                'target': {
                    'price': target_price,
                    'reward_amount': target_price - entry_price,
                    'reward_percent': target_data.get('target_percent', 3.0),
                    'rr_ratio': target_data.get('rr_ratio', 3.0),
                },
                
                # Position sizing
                'position': {
                    'quantity': quantity,
                    'total_risk': quantity * (entry_price - stop_loss),
                    'total_reward': quantity * (target_price - entry_price),
                },
                
                # Support/Resistance
                'levels': {
                    'support': entry_data.get('support'),
                    'resistance': entry_data.get('resistance'),
                },
                
                # Exit strategies
                'exit_strategies': self.generate_exit_strategies(symbol, entry_price, target_price, stop_loss)
            }
            
            return signal
        
        except Exception as e:
            logger.error(f"Error generating signal: {e}")
            return {}
    
    def generate_exit_strategies(self, symbol: str, entry: float, target: float, sl: float) -> Dict:
        """
        Generate multiple exit strategies
        
        Strategies:
        1. Target profit (full exit)
        2. Partial exit at 50% target (secure 50%)
        3. Trailing stop (follow profit)
        4. Time-based exit
        5. Support level exit
        """
        
        strategies = {}
        
        # Strategy 1: Target exit
        strategies['target_exit'] = {
            'name': 'TARGET EXIT',
            'exit_price': target,
            'profit': target - entry,
            'profit_percent': (target - entry) / entry * 100,
            'description': f'Exit at target price ₹{target:.2f}'
        }
        
        # Strategy 2: Partial exit at midway
        midway = sl + (target - sl) / 2
        strategies['partial_exit_1'] = {
            'name': 'PARTIAL EXIT (50%)',
            'exit_price': midway,
            'profit': midway - entry,
            'profit_percent': (midway - entry) / entry * 100,
            'description': f'Exit 50% at ₹{midway:.2f}, let rest run'
        }
        
        # Strategy 3: Trailing stop (2% below high)
        strategies['trailing_stop'] = {
            'name': 'TRAILING STOP',
            'trail_percent': 2.0,
            'description': 'Exit when price drops 2% from high'
        }
        
        # Strategy 4: Time-based exit
        strategies['time_based'] = {
            'name': 'TIME BASED',
            'duration_days': 5,
            'description': 'Exit after 5 days regardless of profit/loss'
        }
        
        # Strategy 5: Stop loss
        strategies['stop_loss'] = {
            'name': 'STOP LOSS',
            'exit_price': sl,
            'loss': sl - entry,
            'loss_percent': (sl - entry) / entry * 100,
            'description': f'Cut loss at stop loss ₹{sl:.2f}'
        }
        
        return strategies
    
    def display_trading_plan(self, signal: Dict):
        """Display formatted trading plan"""
        
        if not signal:
            logger.warning("No signal to display")
            return
        
        print(f"\n{'='*80}")
        print(f"TRADING PLAN: {signal['symbol']} - {signal['signal_type']}")
        print(f"{'='*80}\n")
        
        # Entry
        print("📍 ENTRY:")
        entry = signal.get('entry', {})
        print(f"  Price:       ₹{entry.get('price', 0):.2f}")
        print(f"  Strategy:    {entry.get('strategy', 'N/A')}")
        print(f"  Reason:      {entry.get('reason', 'N/A')}")
        print(f"  Current:     ₹{entry.get('current_price', 0):.2f}")
        print(f"  Distance:    {entry.get('distance_to_entry', 0):.2f}%")
        
        # Stop Loss
        print(f"\n🛑 STOP LOSS:")
        sl = signal.get('stop_loss', {})
        print(f"  Price:       ₹{sl.get('price', 0):.2f}")
        print(f"  Risk:        ₹{sl.get('risk_amount', 0):.2f} ({sl.get('risk_percent', 0):.2f}%)")
        print(f"  Method:      {sl.get('method', 'N/A')}")
        
        # Target
        print(f"\n🎯 TARGET:")
        tgt = signal.get('target', {})
        print(f"  Price:       ₹{tgt.get('price', 0):.2f}")
        print(f"  Reward:      ₹{tgt.get('reward_amount', 0):.2f} ({tgt.get('reward_percent', 0):.2f}%)")
        print(f"  R:R Ratio:   1:{tgt.get('rr_ratio', 0):.1f}")
        
        # Position size
        print(f"\n📊 POSITION:")
        pos = signal.get('position', {})
        print(f"  Quantity:    {pos.get('quantity', 0)} shares")
        print(f"  Total Risk:  ₹{pos.get('total_risk', 0):.2f}")
        print(f"  Max Reward:  ₹{pos.get('total_reward', 0):.2f}")
        
        # Support/Resistance
        print(f"\n📈 LEVELS:")
        levels = signal.get('levels', {})
        if levels.get('support'):
            print(f"  Support:     ₹{levels.get('support', 0):.2f}")
        if levels.get('resistance'):
            print(f"  Resistance:  ₹{levels.get('resistance', 0):.2f}")
        
        # Exit strategies
        print(f"\n🚪 EXIT STRATEGIES:")
        exits = signal.get('exit_strategies', {})
        for key, strategy in exits.items():
            if key == 'target_exit':
                print(f"  1️⃣ {strategy['name']}: At ₹{strategy['exit_price']:.2f} ({strategy['profit_percent']:.1f}%)")
            elif key == 'partial_exit_1':
                print(f"  2️⃣ {strategy['name']}: At ₹{strategy['exit_price']:.2f} ({strategy['profit_percent']:.1f}%)")
            elif key == 'trailing_stop':
                print(f"  3️⃣ {strategy['name']}: 2% trailing stop")
            elif key == 'time_based':
                print(f"  4️⃣ {strategy['name']}: After 5 days")
            elif key == 'stop_loss':
                print(f"  5️⃣ {strategy['name']}: At ₹{strategy['exit_price']:.2f} ({strategy['loss_percent']:.1f}%)")
        
        print(f"\n{'='*80}\n")
