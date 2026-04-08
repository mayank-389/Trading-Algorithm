"""
IMPROVED SIGNAL GENERATOR - HIGH PROBABILITY ONLY
Focus on quality over quantity to improve win rate to 50%+
"""

import pandas as pd
import numpy as np
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ImprovedSignalGenerator:
    """
    Selective signal generator for high-probability trades
    Target: 50%+ win rate, fewer but better quality signals
    """
    
    def __init__(self):
        pass
    
    def generate_signal(self, df: pd.DataFrame) -> dict:
        """
        SELECTIVE signal generation - High probability setups ONLY
        Key improvements:
        1. Remove low-confidence fallback rules
        2. Require multiple confirmations
        3. Better risk/reward ratios
        4. Stricter support/resistance rules
        """
        
        try:
            if len(df) < 50:  # Need more data for better analysis
                return {'signal': 'HOLD', 'confidence': 0}
            
            current_price = float(df['Close'].iloc[-1])
            
            # ==== CALCULATE INDICATORS ====
            
            # Trend: 20, 50, 200-period EMAs
            ema_20 = float(df['Close'].ewm(span=20, adjust=False).mean().iloc[-1])
            ema_50 = float(df['Close'].ewm(span=50, adjust=False).mean().iloc[-1])
            ema_200 = float(df['Close'].ewm(span=200, adjust=False).mean().iloc[-1])
            
            price_above_ema20 = current_price > ema_20
            price_above_ema50 = current_price > ema_50
            price_above_ema200 = current_price > ema_200
            
            # Strong uptrend = All EMAs aligned
            strong_uptrend = ema_20 > ema_50 > ema_200
            ema_uptrend = ema_20 > ema_50  # Relaxed version
            
            # Momentum - 5 and 10 period
            momentum_5d = (current_price - float(df['Close'].iloc[-5])) / float(df['Close'].iloc[-5]) * 100 if len(df) >= 5 else 0
            momentum_10d = (current_price - float(df['Close'].iloc[-10])) / float(df['Close'].iloc[-10]) * 100 if len(df) >= 10 else 0
            
            # RSI-like: Price position in range
            swing_high_20 = float(df['High'].iloc[-20:].max())
            swing_low_20 = float(df['Low'].iloc[-20:].min())
            swing_high_50 = float(df['High'].iloc[-50:].max())
            swing_low_50 = float(df['Low'].iloc[-50:].min())
            
            price_range_20 = swing_high_20 - swing_low_20
            price_position_20 = (current_price - swing_low_20) / price_range_20 if price_range_20 > 0 else 0.5
            
            price_range_50 = swing_high_50 - swing_low_50
            price_position_50 = (current_price - swing_low_50) / price_range_50 if price_range_50 > 0 else 0.5
            
            # Oversold criteria (stronger: lower 20% not 40%)
            oversold = price_position_50 < 0.20
            
            # Volume analysis
            try:
                current_vol = float(df['Volume'].iloc[-1])
                avg_vol_20 = float(df['Volume'].iloc[-20:].mean())
                volume_ratio = current_vol / avg_vol_20 if avg_vol_20 > 0 else 1
                high_volume = volume_ratio > 0.8  # Need 80%+ of average
            except:
                volume_ratio = 1
                high_volume = False
            
            # Price action - higher lows in recent bars
            recent_closes = df['Close'].iloc[-10:].values
            higher_lows = all(recent_closes[i] <= recent_closes[i+1] for i in range(len(recent_closes)-1))
            
            # Support/Resistance levels
            support_20 = swing_low_20
            support_50 = swing_low_50
            resistance_20 = swing_high_20
            
            # ==== HIGH-PROBABILITY ENTRY RULES ====
            signal = 'HOLD'
            confidence = 0
            entry_reason = []
            
            # ===== RULE 1: STRONG UPTREND + PULLBACK (HIGH PROBABILITY) =====
            # All conditions must be met
            if strong_uptrend and price_above_ema20 and price_above_ema50:
                # Check for pullback to support
                distance_to_support = ((current_price - support_20) / support_20) * 100
                if distance_to_support < 5:  # Within 5% of support
                    signal = 'BUY'
                    confidence = 70  # HIGH CONFIDENCE
                    entry_reason.append("StrongTrendPullback")
                    
                    # Bonus if volume confirms
                    if high_volume:
                        confidence += 10
                        entry_reason.append("HighVolume")
            
            # ===== RULE 2: OVERSOLD + UPTREND REVERSAL (HIGH PROBABILITY) =====
            # Multiple confirmations required
            elif oversold and (momentum_10d > -5):  # Stopped falling
                if price_above_ema50:  # Still above long-term MA
                    signal = 'BUY'
                    confidence = 65
                    entry_reason.append("OversoldReversal")
                    
                    if higher_lows:
                        confidence += 10
                        entry_reason.append("HigherLows")
                    
                    if high_volume:
                        confidence += 10
                        entry_reason.append("HighVolume")
            
            # ===== RULE 3: BREAKOUT FROM CONSOLIDATION (MEDIUM-HIGH PROBABILITY) =====
            # Price has been consolidating then breaks up with volume
            elif (0.4 <= price_position_50 <= 0.6):  # Mid-range
                # Just crossed above 20-EMA
                ema_20_prev = float(df['Close'].shift(1).ewm(span=20, adjust=False).mean().iloc[-1])
                price_2_bars_ago = float(df['Close'].iloc[-2])
                crossed_above_20 = (price_2_bars_ago <= ema_20_prev) and (current_price > ema_20)
                
                if crossed_above_20 and high_volume:
                    signal = 'BUY'
                    confidence = 60
                    entry_reason.append("ConsolidationBreakout")
                    
                    if ema_uptrend:
                        confidence += 10
                        entry_reason.append("EMAAlignment")
            
            # ===== RULE 4: SUPPORT BOUNCE WITH CONFIRMATION =====
            # Price near recent low + positive momentum
            elif (current_price <= support_20 * 1.01) and (momentum_5d > -1):
                if price_above_ema20:  # Must be above short-term MA
                    signal = 'BUY'
                    confidence = 55
                    entry_reason.append("SupportBounce")
                    
                    if high_volume:
                        confidence += 10
                        entry_reason.append("HighVolume")
            
            # === NO FALLBACK RULES - If none above, stay in HOLD ===
            
            # Cap confidence at 85%
            confidence = min(confidence, 85)
            
            # Only return BUY if confidence >= 50 (high probability only!)
            if signal == 'BUY' and confidence < 50:
                return {'signal': 'HOLD', 'confidence': 0}
            
            if signal == 'HOLD':
                return {'signal': 'HOLD', 'confidence': 0}
            
            # ==== IMPROVED RISK/REWARD CALCULATION ====
            
            # Dynamic stop-loss based on volatility
            atr_14 = self._calculate_atr(df, 14)
            
            # Stop-loss: 1.5x ATR below entry or 2% below support, whichever is lower
            stop_option1 = current_price - (atr_14 * 1.5)
            stop_option2 = support_20 * 0.98
            stop_loss = min(stop_option1, stop_option2)
            
            # Risk amount
            risk_amount = current_price - stop_loss
            
            # Target: 3:1 reward/risk ratio (improved from 2:1)
            # This means we need 35% win rate to break even, so 55%+ is profitable
            target = current_price + (risk_amount * 3)
            
            # For low confidence signals, reduce to 2:1
            if confidence < 60:
                target = current_price + (risk_amount * 2)
            
            return {
                'signal': signal,
                'confidence': confidence,
                'entry_price': current_price,
                'stop_loss': stop_loss,
                'target': target,
                'risk_reward_ratio': (target - current_price) / (current_price - stop_loss) if risk_amount > 0 else 0,
                'entry_reason': ', '.join(entry_reason) if entry_reason else 'None',
                'factors': {
                    'strong_uptrend': strong_uptrend,
                    'above_ema50': price_above_ema50,
                    'above_ema200': price_above_ema200,
                    'momentum_positive': momentum_5d > 0,
                    'high_volume': high_volume,
                    'oversold': oversold,
                    'support_nearby': (current_price - support_20) / support_20 < 0.05
                }
            }
            
        except Exception as e:
            logger.error(f"Signal error: {e}")
            return {'signal': 'HOLD', 'confidence': 0}
    
    def _calculate_atr(self, df, period=14):
        """Calculate Average True Range"""
        try:
            high_low = df['High'] - df['Low']
            high_close = abs(df['High'] - df['Close'].shift())
            low_close = abs(df['Low'] - df['Close'].shift())
            
            tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
            atr = tr.ewm(span=period, adjust=False).mean().iloc[-1]
            return atr if atr > 0 else df['Close'].iloc[-1] * 0.02  # Default to 2%
        except:
            return df['Close'].iloc[-1] * 0.02

