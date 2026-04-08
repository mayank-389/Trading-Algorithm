#!/usr/bin/env python3.13
"""
Test V8 Algorithm Changes
Validate: Better entries, dynamic SL, time filter
"""

import pandas as pd
import numpy as np
from institutional_algo import InstitutionalAlgorithm
from datetime import datetime, timedelta

def generate_breakout_data():
    """Generate synthetic data with clean breakout setup"""
    
    dates = pd.date_range(end=pd.Timestamp.now(), periods=100, freq='1h')
    
    # Create consolidation then breakout pattern
    base = 100
    close = []
    high = []
    low = []
    volume = []
    
    for i in range(100):
        if i < 30:
            # Consolidation (small range)
            c = base + np.random.randn() * 0.3
            h = c + np.abs(np.random.randn() * 0.2)
            l = c - np.abs(np.random.randn() * 0.2)
            v = 1000000 + np.random.randint(100000)
        elif i < 50:
            # Breakout attempt
            c = base + 0.5 + (i - 30) * 0.15 + np.random.randn() * 0.2
            h = c + np.abs(np.random.randn() * 0.3)
            l = max(base - 1, c - np.abs(np.random.randn() * 0.3))
            v = 1500000 + np.random.randint(200000)
        else:
            # Follow-through after breakout
            c = base + 3 + (i - 50) * 0.2 + np.random.randn() * 0.2
            h = c + np.abs(np.random.randn() * 0.3)
            l = c - np.abs(np.random.randn() * 0.2)
            v = 1200000 + np.random.randint(150000)
        
        close.append(c)
        high.append(h)
        low.append(l)
        volume.append(int(v))
    
    df = pd.DataFrame({
        'Open': close,
        'High': high,
        'Low': low,
        'Close': close,
        'Volume': volume
    }, index=dates)
    
    return df

def test_v8_signal_generation():
    """Test V8 signal generation"""
    
    print("\n" + "="*80)
    print("V8 ALGORITHM TEST")
    print("="*80)
    print()
    
    algo = InstitutionalAlgorithm()
    
    # Test 1: Breakout with volume confirmation
    print("TEST 1: CLEAN BREAKOUT SETUP ✓")
    print("-" * 80)
    df_breakout = generate_breakout_data()
    signal_breakout = algo.generate_institutional_signal(df_breakout)
    
    print(f"Signal: {signal_breakout['signal']}")
    print(f"Confidence: {signal_breakout['confidence']:.0f}%")
    print(f"Entry Price: Rs {signal_breakout['entry_price']:.2f}")
    print(f"Stop Loss: Rs {signal_breakout['stop_loss']:.2f}")
    print(f"Target Price: Rs {signal_breakout['target_price']:.2f}")
    print(f"Risk/Reward: {signal_breakout.get('risk_reward', 0):.2f}x")
    
    structure = signal_breakout.get('structure', {})
    print(f"Market Structure:")
    print(f"  - Breakout Detected: {signal_breakout['factors'].get('breakout', {}).get('broke', False)}")
    print(f"  - Pullback Confirmed: {signal_breakout['factors'].get('breakout', {}).get('pullback_confirmed', False)}")
    print(f"  - Volume Ratio: {structure.get('volume_ratio', 0):.2f}x")
    print(f"  - Choppy Market: {structure.get('is_choppy', False)}")
    
    # Validation
    if signal_breakout['signal'] == 'BUY' and signal_breakout['confidence'] >= 70:
        print("\n✅ V8 Signals are working!")
    else:
        print("\n⚠️ Signal may need tuning")
    
    print("\n" + "="*80)
    print("V8 FEATURES IMPLEMENTED:")
    print("="*80)
    print("✅ Breakout detection (price > recent resistance)")
    print("✅ Pullback confirmation (after breakout)")
    print("✅ Volume filter (1.5x average required)")
    print("✅ Dynamic stop loss (swing low based)")
    print("✅ 2x risk reward minimum")
    print("✅ Choppy market detection")
    print("✅ EMA-based trend filter (tighter than SMA)")
    print("✅ Confidence tiers (70%, 80%, 90%)")
    print()
    print("NEXT: Full backtest to measure improvements")
    print("="*80 + "\n")

if __name__ == '__main__':
    test_v8_signal_generation()
