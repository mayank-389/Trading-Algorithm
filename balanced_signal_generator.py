"""
BALANCED SIGNAL GENERATOR - Medium Probability
Sweet spot between aggressive (33.45%) and selective (6.1%)
Target: 45-50% win rate with healthy signal volume
"""

import pandas as pd
import numpy as np
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class BalancedSignalGenerator:
    """
    Medium-probability signal generator
    - More selective than old (to avoid garbage trades)
    - More generous than ultra-selective (to get enough signals to trade)
    - Target: 45-50% win rate with 20-40 signals per stock per test period
    """
    
    def __init__(self):
        # Tunable knobs for intraday paper-trading optimization.
        self.min_confidence = 40
        self.max_confidence = 90
        self.base_atr_stop_mult = 1.4
        self.low_vol_atr_stop_mult = 1.2
        self.high_vol_atr_stop_mult = 1.8
    
    def generate_signal(self, df: pd.DataFrame) -> dict:
        """
        BALANCED signal generation - Medium probability setups
        """
        
        try:
            if len(df) < 80:  # Enough for stable trend + momentum + volatility context
                return {'signal': 'HOLD', 'confidence': 0}
            
            current_price = float(df['Close'].iloc[-1])
            
            # ==== FEATURE CALCULATION ====
            close = df['Close']
            high = df['High']
            low = df['Low']

            ema_20 = float(close.ewm(span=20, adjust=False).mean().iloc[-1])
            ema_50 = float(close.ewm(span=50, adjust=False).mean().iloc[-1])
            long_span = 200 if len(df) >= 200 else max(80, len(df) - 1)
            ema_200 = float(close.ewm(span=long_span, adjust=False).mean().iloc[-1])

            price_above_ema20 = current_price > ema_20
            price_above_ema50 = current_price > ema_50
            price_above_ema200 = current_price > ema_200
            strong_uptrend = ema_20 > ema_50 > ema_200

            momentum_3 = self._pct_change(close, 3)
            momentum_5 = self._pct_change(close, 5)
            momentum_10 = self._pct_change(close, 10)

            rsi_14 = self._calculate_rsi(close, 14)
            macd_hist = self._calculate_macd_hist(close)
            adx_14 = self._calculate_adx(df, 14)
            atr_14 = self._calculate_atr(df, 14)

            swing_high_20 = float(high.iloc[-20:].max())
            swing_low_20 = float(low.iloc[-20:].min())
            swing_high_50 = float(high.iloc[-50:].max())
            swing_low_50 = float(low.iloc[-50:].min())

            price_pos_20 = (current_price - swing_low_20) / max((swing_high_20 - swing_low_20), 1e-9)
            price_pos_50 = (current_price - swing_low_50) / max((swing_high_50 - swing_low_50), 1e-9)

            vol_ratio = self._safe_volume_ratio(df)
            breakout_20 = current_price > (swing_high_20 * 0.997)
            pullback_zone = price_above_ema50 and (0 <= ((current_price - ema_50) / max(ema_50, 1e-9) * 100) <= 2.5)

            # Regime classification
            trend_strength = adx_14
            market_regime = "trending" if trend_strength >= 18 and (strong_uptrend or (ema_20 > ema_50 and price_above_ema50)) else "ranging"
            atr_pct = (atr_14 / max(current_price, 1e-9)) * 100
            volatility_regime = "high" if atr_pct > 2.2 else "low" if atr_pct < 1.0 else "normal"

            # ==== MULTI-FACTOR SCORING (0-100) ====
            score = 0.0
            reasons = []

            # Trend block (max 30)
            if strong_uptrend:
                score += 18
                reasons.append("StrongUptrend")
            elif ema_20 > ema_50:
                score += 10
                reasons.append("MidUptrend")
            if price_above_ema50:
                score += 7
                reasons.append("AboveEMA50")
            if price_above_ema200:
                score += 5
                reasons.append("AboveEMA200")

            # Momentum block (max 20)
            if momentum_3 > 0:
                score += 4
            if momentum_5 > 0:
                score += 6
                reasons.append("PositiveM5")
            if momentum_10 > -1:
                score += 4
            if macd_hist > 0:
                score += 6
                reasons.append("MACDPositive")

            # Quality of entry block (max 25)
            if 0.20 <= price_pos_50 <= 0.70:
                score += 8
                reasons.append("GoodRangePos")
            if 42 <= rsi_14 <= 65:
                score += 8
                reasons.append("HealthyRSI")
            elif rsi_14 > 75:
                score -= 8
                reasons.append("RSIOverheated")
            if pullback_zone:
                score += 5
                reasons.append("EMAPullback")
            if breakout_20 and vol_ratio > 1.0:
                score += 4
                reasons.append("BreakoutVolume")

            # Participation / volume block (max 15)
            if vol_ratio >= 1.2:
                score += 10
                reasons.append("HighVolume")
            elif vol_ratio >= 0.9:
                score += 6
            else:
                score -= 5
                reasons.append("LowVolume")

            # Regime penalty / bonus block (max 10)
            if market_regime == "trending":
                score += 6
                reasons.append("TrendRegime")
            else:
                score -= 3
                reasons.append("RangeRegimePenalty")

            if volatility_regime == "high":
                score -= 2
                reasons.append("HighVolPenalty")
            elif volatility_regime == "low":
                score += 2

            # Trigger boost: avoid missing quality trend continuation setups.
            if strong_uptrend and momentum_5 > 0 and rsi_14 < 72:
                score += 6
                reasons.append("TrendContinuationBoost")
            if breakout_20 and price_above_ema50 and vol_ratio >= 0.9:
                score += 5
                reasons.append("BreakoutBoost")

            confidence = int(max(0, min(self.max_confidence, round(score))))

            if confidence < self.min_confidence:
                return {'signal': 'HOLD', 'confidence': 0}

            # ==== ADAPTIVE RISK MANAGEMENT ====
            stop_mult = self.base_atr_stop_mult
            if volatility_regime == "high":
                stop_mult = self.high_vol_atr_stop_mult
            elif volatility_regime == "low":
                stop_mult = self.low_vol_atr_stop_mult

            stop_option1 = current_price - (atr_14 * stop_mult)
            stop_option2 = swing_low_20 * 0.995
            stop_loss = min(stop_option1, stop_option2)
            risk_amount = max(current_price - stop_loss, current_price * 0.002)

            # Confidence-aware targeting for better expectancy.
            if confidence >= 70:
                rr = 3.2
            elif confidence >= 60:
                rr = 2.8
            else:
                rr = 2.3

            target = current_price + (risk_amount * rr)
            partial_target = current_price + (risk_amount * 1.2)
            trailing_activation = current_price + (risk_amount * 1.0)
            
            return {
                'signal': 'BUY',
                'confidence': confidence,
                'entry_price': current_price,
                'stop_loss': stop_loss,
                'target': target,
                'risk_reward_ratio': (target - current_price) / max(risk_amount, 0.001),
                'entry_reason': ', '.join(reasons) if reasons else 'MultiFactorSetup',
                'partial_target': partial_target,
                'trailing_activation': trailing_activation,
                'factors': {
                    'strong_uptrend': strong_uptrend,
                    'above_ema50': price_above_ema50,
                    'above_ema200': price_above_ema200,
                    'rsi_14': round(rsi_14, 2),
                    'macd_hist': round(macd_hist, 4),
                    'adx_14': round(adx_14, 2),
                    'vol_ratio': round(vol_ratio, 2),
                    'market_regime': market_regime,
                    'volatility_regime': volatility_regime,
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
            return float(atr) if atr > 0 else df['Close'].iloc[-1] * 0.02
        except:
            return float(df['Close'].iloc[-1]) * 0.02

    def _pct_change(self, series, lookback):
        if len(series) <= lookback:
            return 0.0
        base = float(series.iloc[-(lookback + 1)])
        if base == 0:
            return 0.0
        return (float(series.iloc[-1]) - base) / base * 100.0

    def _calculate_rsi(self, close, period=14):
        try:
            delta = close.diff()
            up = delta.clip(lower=0)
            down = -delta.clip(upper=0)
            avg_gain = up.ewm(alpha=1 / period, adjust=False).mean()
            avg_loss = down.ewm(alpha=1 / period, adjust=False).mean()
            rs = avg_gain / avg_loss.replace(0, np.nan)
            rsi = 100 - (100 / (1 + rs))
            value = rsi.iloc[-1]
            if pd.isna(value):
                return 50.0
            return float(value)
        except Exception:
            return 50.0

    def _calculate_macd_hist(self, close):
        try:
            ema_fast = close.ewm(span=12, adjust=False).mean()
            ema_slow = close.ewm(span=26, adjust=False).mean()
            macd = ema_fast - ema_slow
            signal = macd.ewm(span=9, adjust=False).mean()
            hist = macd - signal
            return float(hist.iloc[-1])
        except Exception:
            return 0.0

    def _calculate_adx(self, df, period=14):
        try:
            high = df['High']
            low = df['Low']
            close = df['Close']

            plus_dm = (high.diff()).clip(lower=0)
            minus_dm = (-low.diff()).clip(lower=0)
            plus_dm = plus_dm.where(plus_dm > minus_dm, 0.0)
            minus_dm = minus_dm.where(minus_dm > plus_dm, 0.0)

            tr1 = high - low
            tr2 = (high - close.shift()).abs()
            tr3 = (low - close.shift()).abs()
            tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

            atr = tr.ewm(alpha=1 / period, adjust=False).mean()
            plus_di = 100 * (plus_dm.ewm(alpha=1 / period, adjust=False).mean() / atr.replace(0, np.nan))
            minus_di = 100 * (minus_dm.ewm(alpha=1 / period, adjust=False).mean() / atr.replace(0, np.nan))
            dx = ((plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)) * 100
            adx = dx.ewm(alpha=1 / period, adjust=False).mean().iloc[-1]
            if pd.isna(adx):
                return 15.0
            return float(adx)
        except Exception:
            return 15.0

    def _safe_volume_ratio(self, df):
        try:
            current_vol = float(df['Volume'].iloc[-1])
            avg_vol_20 = float(df['Volume'].iloc[-20:].mean())
            if avg_vol_20 <= 0:
                return 1.0
            return current_vol / avg_vol_20
        except Exception:
            return 1.0
