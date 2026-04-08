"""
TEST DATA FETCHING
Verify all stocks can be fetched without errors
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
import sys

VERIFIED_STOCKS = [
    'ADANIPORTS', 'ASIANPAINT', 'AXISBANK', 'BAJAJFINSV', 'BAJAJHLDNG', 'BATAINDIA',
    'BHARTIARTL', 'BRITANNIA', 'CIPLA', 'COLPAL', 'DIVISLAB', 'DRREDDY', 'EICHERMOT',
    'GAIL', 'GODREJCP', 'HCLTECH', 'HDFCBANK', 'HEROMOTOCO', 'HINDALCO', 'HINDUNILVR',
    'ICICIBANK', 'IGL', 'INDIGO', 'INFY', 'IOC', 'ITC', 'JSWSTEEL', 'KOTAKBANK', 'LT',
    'LUPIN', 'M&M', 'MARUTI', 'NESTLEIND', 'NMDC', 'NTPC', 'ONGC', 'POWERGRID',
    'RELIANCE', 'SBIN', 'SUNPHARMA', 'TATACONSUM', 'TATASTEEL', 'TCS', 'TITAN',
    'ULTRACEMCO', 'WIPRO'
]


def test_stock_fetch(symbol, days=3650):
    """Test fetching data for a single stock"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Fetch data
        df = yf.download(
            symbol + ".NS",
            start=start_date,
            end=end_date,
            progress=False,
            threads=False,
            timeout=10
        )
        
        if df is None or len(df) == 0:
            return {'symbol': symbol, 'status': 'FAIL', 'reason': 'No data', 'candles': 0}
        
        # Handle multi-index columns more carefully
        try:
            if isinstance(df.columns, pd.MultiIndex):
                # Get only the data columns (not MultiIndex)
                open_col = [col for col in df.columns if col[0] == 'Open']
                high_col = [col for col in df.columns if col[0] == 'High']
                low_col = [col for col in df.columns if col[0] == 'Low']
                close_col = [col for col in df.columns if col[0] == 'Close']
                volume_col = [col for col in df.columns if col[0] == 'Volume']
                
                if open_col and high_col and low_col and close_col and volume_col:
                    df_clean = pd.DataFrame({
                        'Open': df[open_col[0]],
                        'High': df[high_col[0]],
                        'Low': df[low_col[0]],
                        'Close': df[close_col[0]],
                        'Volume': df[volume_col[0]]
                    })
                    df = df_clean
                else:
                    return {'symbol': symbol, 'status': 'FAIL', 'reason': 'Cannot extract columns', 'candles': 0}
            
            # Remove duplicate index values
            df = df[~df.index.duplicated(keep='first')]
            
            # Clean data
            df = df.dropna()
            df = df[df['Volume'] > 0]
            df = df[(df['Open'] > 0) & (df['Close'] > 0) & (df['High'] > 0) & (df['Low'] > 0)]
            
        except Exception as clean_error:
            return {'symbol': symbol, 'status': 'FAIL', 'reason': f'Clean: {str(clean_error)[:30]}', 'candles': 0}
        
        # Get statistics
        candles = len(df)
        if candles < 2000:
            return {'symbol': symbol, 'status': 'FAIL', 'reason': f'Only {candles} candles', 'candles': candles}
        
        recent_price = float(df['Close'].iloc[-1])
        
        return {
            'symbol': symbol,
            'status': 'OK',
            'candles': candles,
            'recent_price': recent_price
        }
        
    except Exception as e:
        return {'symbol': symbol, 'status': 'ERROR', 'reason': str(e)[:50], 'candles': 0}


def main():
    print("\n" + "="*80)
    print("TESTING DATA FETCHING - All 46 verified stocks")
    print("="*80 + "\n")
    
    results = []
    
    print("Fetching data from parallel workers (8 concurrent)...\n")
    
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(test_stock_fetch, symbol): symbol for symbol in VERIFIED_STOCKS}
        
        completed = 0
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            completed += 1
            
            symbol = result['symbol']
            status = result['status']
            
            if status == 'OK':
                candles = result['candles']
                price = result['recent_price']
                print(f"  ✓ {symbol:12} | {candles:4} candles | ₹{price:8.2f}")
            else:
                reason = result.get('reason', 'Unknown')
                print(f"  ✗ {symbol:12} | {status:5} | {reason}")
            
            if completed % 10 == 0:
                print(f"  ({completed}/{len(VERIFIED_STOCKS)})")
    
    # Summary
    print("\n" + "="*80)
    
    ok_stocks = [r for r in results if r['status'] == 'OK']
    failed_stocks = [r for r in results if r['status'] != 'OK']
    
    print(f"\nRESULTS:")
    print(f"  ✓ Successful: {len(ok_stocks)}/{len(VERIFIED_STOCKS)}")
    print(f"  ✗ Failed: {len(failed_stocks)}/{len(VERIFIED_STOCKS)}")
    
    if failed_stocks:
        print(f"\n⚠ Stocks with issues:")
        for stock in failed_stocks:
            print(f"    - {stock['symbol']}: {stock.get('reason', stock['status'])}")
    
    if ok_stocks:
        print(f"\n✓ Data Statistics (from {len(ok_stocks)} successful stocks):")
        total_candles = sum(r['candles'] for r in ok_stocks)
        avg_candles = total_candles / len(ok_stocks)
        print(f"    Avg candles per stock: {avg_candles:.0f}")
        print(f"    Total data points: {total_candles:,}")
        
        # Show sample stocks
        print(f"\n  Sample stocks ready for training:")
        for r in sorted(ok_stocks, key=lambda x: x['symbol'])[:5]:
            print(f"    - {r['symbol']:12} | {r['candles']} candles | Current: ₹{r['recent_price']:.2f}")
    
    print("\n" + "="*80)
    
    if len(ok_stocks) == len(VERIFIED_STOCKS):
        print("\n✅ ALL STOCKS READY FOR TRAINING!\n")
        return 0
    else:
        print(f"\n⚠ {len(failed_stocks)} stocks need attention\n")
        return 1


if __name__ == '__main__':
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n❌ Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
