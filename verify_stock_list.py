"""
VERIFY AND CLEAN STOCK LIST
Remove delisted stocks and verify all have 10+ years of data
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import sys

CANDIDATE_STOCKS = [
    'RELIANCE', 'TCS', 'INFY', 'HDFC', 'ICICIBANK', 'HCLTECH', 'WIPRO', 
    'ASIANPAINT', 'MARUTI', 'LT', 'BAJAJFINSV', 'ITC', 'SBILIFE', 
    'SUNPHARMA', 'HINDUNILVR', 'KOTAKBANK', 'AXISBANK', 'BAJAJHLDNG',
    'TITAN', 'M&M', 'BHARTIARTL', 'HDFCBANK', 'ULTRACEMCO', 'NESTLEIND',
    'POWERGRID', 'JSWSTEEL', 'TATASTEEL', 'ADANIPORTS', 
    'GAIL', 'ONGC', 'IOC', 'NTPC', 'HEROMOTOCO', 'EICHERMOT',
    'DRREDDY', 'CIPLA', 'LUPIN', 'DIVISLAB', 'BRITANNIA',
    'COLPAL', 'BATAINDIA', 'GODREJCP', 'IGL', 
    'HINDALCO', 'NMDC', 'TATACONSUM', 'SBIN', 'INDIGO'
]

MIN_CANDLES = 2400  # ~9.6 years minimum for training

def verify_stock(symbol):
    """Verify a single stock has valid 10+ year data"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=3650)
        
        print(f"  Fetching {symbol}...", end=' ', flush=True)
        
        # Fetch with .NS suffix for Indian stocks
        df = yf.download(
            symbol + ".NS", 
            start=start_date, 
            end=end_date, 
            progress=False,
            threads=False
        )
        
        if df is None or len(df) == 0:
            print(f"❌ No data (delisted/invalid)")
            return False
        
        # Clean columns
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)
        
        # Check for required columns
        if not all(col in df.columns for col in ['Open', 'High', 'Low', 'Close', 'Volume']):
            print(f"❌ Missing columns")
            return False
        
        # Basic data validation
        df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
        df = df.dropna()
        df = df[df['Volume'] > 0]
        df = df[(df['Open'] > 0) & (df['Close'] > 0) & (df['High'] > 0) & (df['Low'] > 0)]
        
        if len(df) < MIN_CANDLES:
            print(f"❌ Only {len(df)} candles (need {MIN_CANDLES})")
            return False
        
        # Check data quality
        if df['Close'].isnull().sum() > 0:
            print(f"❌ Has null values")
            return False
        
        # Check price range is reasonable (not all same price)
        if df['Close'].std() < 0.01:
            print(f"❌ No price variation")
            return False
        
        print(f"✓ {len(df)} candles (valid)")
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)[:30]}")
        return False


def main():
    print("\n" + "="*80)
    print("VERIFYING STOCK LIST - Checking all have 10+ years of data")
    print("="*80 + "\n")
    
    verified = []
    delisted = []
    
    print(f"Total stocks to verify: {len(CANDIDATE_STOCKS)}\n")
    
    for symbol in sorted(CANDIDATE_STOCKS):
        if verify_stock(symbol):
            verified.append(symbol)
        else:
            delisted.append(symbol)
    
    print("\n" + "="*80)
    print(f"\nRESULTS:")
    print(f"  Valid stocks: {len(verified)}/{len(CANDIDATE_STOCKS)}")
    print(f"  Delisted/Invalid: {len(delisted)}")
    
    if delisted:
        print(f"\n⚠ Stocks to REMOVE:")
        for s in sorted(delisted):
            print(f"    - {s}")
    
    print(f"\n✓ VERIFIED STOCKS ({len(verified)}):")
    print(f"    {', '.join(sorted(verified))}")
    
    # Generate Python code for the new list
    print("\n" + "="*80)
    print("UPDATED VERIFIED_STOCKS (copy to train_10year_robust.py):\n")
    print("VERIFIED_STOCKS = [")
    for i, stock in enumerate(sorted(verified)):
        if i == len(verified) - 1:
            print(f"    '{stock}'")
        else:
            print(f"    '{stock}',")
    print("]")
    print("\n" + "="*80)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
