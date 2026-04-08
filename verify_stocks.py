"""
STOCK VERIFICATION - Test which stocks are actually available and have good data
Returns a cleaned stock list for training
"""

import yfinance as yf
from datetime import datetime, timedelta
import pandas as pd

# Original list with some bad stocks
CANDIDATE_STOCKS = [
    'RELIANCE', 'TCS', 'INFY', 'HDFC', 'ICICIBANK', 'HCLTECH', 'WIPRO', 
    'ASIANPAINT', 'MARUTI', 'LT', 'BAJAJFINSV', 'ITC', 'SBILIFE', 
    'SUNPHARMA', 'HINDUNILVR', 'KOTAKBANK', 'AXISBANK', 'BAJAJHLDNG',
    'TITAN', 'M&M', 'BHARTIARTL', 'HDFCBANK', 'ULTRACEMCO', 'NESTLEIND',
    'POWERGRID', 'JSWSTEEL', 'TATASTEEL', 'ADANIPORTS', 
    'GAIL', 'ONGC', 'IOC', 'NTPC', 'HEROMOTOCO', 'EICHERMOT',
    'DRREDDY', 'CIPLA', 'LUPIN', 'DIVISLAB', 'BRITANNIA',
    'COLPAL', 'BATAINDIA', 'GODREJCP', 'IGL', 'BANKNIFTY',
    'HINDALCO', 'NMDC', 'TATACONSUM', 'SBIN', 'INDIGO'
]

def test_stock(symbol, days=3650):
    """Test if a stock has good data"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Try fetching
        df = yf.download(symbol + ".NS", start=start_date, end=end_date, 
                        progress=False, threads=False)
        
        if df is None or len(df) < 500:  # Need at least 500 candles (2 years worth)
            return None, "Insufficient data"
        
        # Check for issues
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)
        
        # Check data quality
        if df.isnull().sum().sum() > len(df) * 0.1:  # More than 10% NaN
            return None, "Too many missing values"
        
        # Check for duplicates
        if df.index.duplicated().any():
            return None, "Duplicate index values"
        
        # Check volume
        if (df['Volume'] == 0).sum() > len(df) * 0.15:  # More than 15% zero volume
            return None, "High zero-volume days"
        
        # All good!
        return len(df), f"{len(df)} candles ({len(df)/252:.1f} years)"
        
    except Exception as e:
        return None, str(e)[:50]

def verify_stocks():
    """Verify all stocks and return clean list"""
    
    print("\n" + "="*80)
    print("STOCK VERIFICATION - Testing 10-Year Data Availability")
    print("="*80)
    print("\nVerifying stocks for 10-year (3,650 day) training...\n")
    
    working_stocks = []
    failed_stocks = []
    
    for i, symbol in enumerate(CANDIDATE_STOCKS, 1):
        print(f"[{i:2d}/{len(CANDIDATE_STOCKS)}] Testing {symbol:15}", end=" ... ")
        
        candles, msg = test_stock(symbol)
        
        if candles and candles >= 500:
            working_stocks.append(symbol)
            print(f"✓ {msg}")
        else:
            failed_stocks.append((symbol, msg))
            print(f"✗ {msg}")
    
    print("\n" + "="*80)
    print("VERIFICATION RESULTS")
    print("="*80)
    print(f"\n✓ Working Stocks:  {len(working_stocks)}/{len(CANDIDATE_STOCKS)}")
    print(f"✗ Failed Stocks:   {len(failed_stocks)}/{len(CANDIDATE_STOCKS)}")
    
    if working_stocks:
        print(f"\n✓ VERIFIED STOCKS ({len(working_stocks)}):")
        for stock in working_stocks:
            print(f"  • {stock}")
    
    if failed_stocks:
        print(f"\n✗ FAILED STOCKS ({len(failed_stocks)}):")
        for stock, reason in failed_stocks:
            print(f"  • {stock:15} → {reason}")
    
    return working_stocks

if __name__ == '__main__':
    verified = verify_stocks()
    
    print("\n" + "="*80)
    print("NEXT STEP")
    print("="*80)
    print(f"\nVerified {len(verified)} good stocks for 10-year training!")
    print("Running training with these verified stocks only...")
    print("\nPress Enter to continue with training...")
    input()
