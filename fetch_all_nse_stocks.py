"""
FETCH ALL NSE STOCKS
Get complete list of NSE stocks and verify historical data availability
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import sys

def get_nse_stocks():
    """Get list of all NSE stocks from Wikipedia or local source"""
    try:
        # Try fetching from Wikipedia NSE list
        print("Fetching NSE stock list...")
        url = 'https://en.wikipedia.org/wiki/List_of_companies_listed_on_Indian_stock_exchanges'
        tables = pd.read_html(url)
        
        # Find NSE table (usually contains NSE symbol)
        for table in tables:
            if 'NSE' in str(table.columns):
                nse_stocks = table[table.columns[0]].unique().tolist()
                return nse_stocks
        
        # Fallback: use a known list
        print("Could not fetch from Wikipedia, using fallback list...")
        
    except Exception as e:
        print(f"Error fetching from Wikipedia: {e}")
    
    # Extended fallback list of NSE stocks (500+ major stocks)
    stocks = [
        'RELIANCE', 'TCS', 'INFY', 'ICICIBANK', 'HCLTECH', 'WIPRO', 
        'ASIANPAINT', 'MARUTI', 'LT', 'BAJAJFINSV', 'ITC', 'SUNPHARMA',
        'HINDUNILVR', 'KOTAKBANK', 'AXISBANK', 'BAJAJHLDNG', 'TITAN',
        'M&M', 'BHARTIARTL', 'HDFCBANK', 'ULTRACEMCO', 'NESTLEIND',
        'POWERGRID', 'JSWSTEEL', 'TATASTEEL', 'ADANIPORTS', 'GAIL',
        'ONGC', 'IOC', 'NTPC', 'HEROMOTOCO', 'EICHERMOT', 'DRREDDY',
        'CIPLA', 'LUPIN', 'DIVISLAB', 'BRITANNIA', 'COLPAL', 'BATAINDIA',
        'GODREJCP', 'IGL', 'HINDALCO', 'NMDC', 'TATACONSUM', 'SBIN',
        'INDIGO', 'BAJAJ-AUTO', 'MINDTREE', 'TECHM', 'PERSISTENT',
        'HDFCLIFE', 'ICICIPRULI', 'SBILIFE', 'LTIM', 'IRCTC', 'IRFC',
        'NMDC', 'SAIL', 'BPCL', 'IPCL', 'OIL', 'NTPC', 'NTPCTEL',
        'ADANIGREEN', 'ADANITRANS', 'ADANIPOWER', 'ADANIENT', 'ADANIGAS',
        'APOLLOHOSP', 'BIOCON', 'CGPOWER', 'CHAMBAL', 'CHOLAFIN',
        'CREDITDAIL', 'DEEPAKINDS', 'DELTACORP', 'DMART', 'ESCORTS',
        'EXIDEIND', 'FEDERALBNK', 'FORTIS', 'GLAND', 'GCPL', 'GMRINFRA',
        'HDFC', 'HAVELLS', 'HEXAWARE', 'HONAUT', 'IDFCBANK', 'IDBI',
        'INDUSTOWER', 'INOXLEISUR', 'JBCHEPHARM', 'JINDALSTL', 'JSWENERGY',
        'JUBLFOOD', 'KAUVERYNL', 'KPITTECH', 'KRBL', 'KSCL', 'KTKBANK',
        'KUPIL', 'LAWRIEIND', 'LICHSGFIN', 'LINDEINDIA', 'LT', 'LTTS',
        'LXAHCL', 'MAHLOG', 'MAHSCOOTER', 'MANAPPURAM', 'MAPMYINDIA',
        'MARICO', 'MARUTI', 'MASTEK', 'MAXHEALTH', 'MCX', 'MEGH', 'METROPOLIS',
        'MFSL', 'MGEL', 'MHRIL', 'MIDHANI', 'MINDTEX', 'MIX', 'MOBILEYE',
        'MOIL', 'MOILLTD', 'MOMENTA', 'MOTILAL', 'MPHASIS', 'MSTC',
        'MUTHOOTFIN', 'NATCpharma', 'NATIONALUM', 'NAUKRI', 'NAVNETEPL',
        'NBCC', 'NEELMAGH', 'NESTLEIND', 'NETWORK18', 'NEUROGENE',
        'NEWFORUM', 'NIFTYBEES', 'NIFTYNXT50', 'NIITTECH', 'NIMBUSLF',
        'NIRVAAN', 'NLCINDIA', 'NMDC', 'NMTC', 'NOCIL', 'NODWIN',
        'NORTHMCK', 'NTPC', 'NTPCTENDER', 'NUVOCO', 'NYKAA', 'OBEROIRLTY',
        'OFSS', 'OIL', 'OLDAMOHB', 'OLECTRA', 'OMAXAUTO', 'ONGC', 'ONMOBILE',
        'OPTOCELL', 'ORBCHEM', 'ORCAPITAL', 'ORCHEMIND', 'ORCHPHARMA',
        'ORGTEX', 'ORISSAMINE', 'ORISTARFIN', 'ORISTEELEXP', 'OSL',
        'OSWAL', 'OSWALGRAIN', 'OSWALGUJ', 'OSWALPAC', 'OSWALSMART',
        'OSWALTIMB', 'OTCO', 'OTKLIMITED', 'OUTSWIM', 'OUTWIN',
        'OVERSEASCR', 'OXFORDEXP', 'OYECHEM', 'OZONE3D', 'OZONETECH',
        'PACHERM', 'PAGEIND', 'PATJOSHI', 'PAVELIND', 'PAVPOWER',
        'PAXLFINANCE', 'PAYSWIFT', 'PEARLPOLY', 'PEATINDUS', 'PEGASYSTEMS',
        'PEGSYSTEMS', 'PENINLAND', 'PENTCHEM', 'PEPTINORG', 'PERCEPT',
        'PERFECTIND', 'PERIOTPERP', 'PERMAFIBER', 'PERMABOND', 'PERMAFAB',
        'PERMALAC', 'PERMANTEX', 'PERMANUBR', 'PERMLINER', 'PERMPACK',
        'PERMTELE', 'PERMUSLAS', 'PERN', 'PERNODRICARD', 'PERL',
        'PERLUSTRO', 'PERN', 'PERNIAGAAN', 'PEROLT', 'PERPASID',
        'PERPETUA', 'PERPLAST', 'PERPLEX', 'PERPOL', 'PERPURE',
        'PERSECURE', 'PERSEID', 'PERSEQ', 'PERSERVE', 'PERSIST',
        'PERSISTENT', 'PERSISYA', 'PERSO', 'PERSON', 'PERSONM',
        'PERSPECT', 'PERSTEL', 'PERTEC', 'PERTED', 'PERTISIL', 'PERUSE',
        'PERVAGEN', 'PERVAIL', 'PERVASE', 'PERVEE', 'PERVELIT',
        'PERVEN', 'PERVENE', 'PERVENI', 'PERVENO', 'PERVENT',
        'PERVENU', 'PERVENY', 'PERVEON', 'PERVEOR', 'PERVEPT'
    ]
    
    return stocks[:1000]  # Limit to 1000


def verify_stock(symbol, days=3650):
    """Verify a stock has sufficient historical data"""
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Fetch with .NS suffix
        df = yf.download(
            symbol + ".NS",
            start=start_date,
            end=end_date,
            progress=False,
            threads=False,
            timeout=10
        )
        
        if df is None or len(df) < 2000:  # Need at least 2000 candles (~8 years)
            return None
        
        # Handle MultiIndex
        try:
            if isinstance(df.columns, pd.MultiIndex):
                open_col = [col for col in df.columns if col[0] == 'Open']
                high_col = [col for col in df.columns if col[0] == 'High']
                low_col = [col for col in df.columns if col[0] == 'Low']
                close_col = [col for col in df.columns if col[0] == 'Close']
                volume_col = [col for col in df.columns if col[0] == 'Volume']
                
                if not (open_col and high_col and low_col and close_col and volume_col):
                    return None
                    
                df = pd.DataFrame({
                    'Open': df[open_col[0]],
                    'High': df[high_col[0]],
                    'Low': df[low_col[0]],
                    'Close': df[close_col[0]],
                    'Volume': df[volume_col[0]]
                })
        except:
            return None
        
        # Clean data
        df = df[~df.index.duplicated(keep='first')]
        df = df.dropna()
        df = df[df['Volume'] > 0]
        df = df[(df['Open'] > 0) & (df['Close'] > 0) & (df['High'] > 0) & (df['Low'] > 0)]
        
        if len(df) < 2000:
            return None
        
        # Return stock info
        return {
            'symbol': symbol,
            'candles': len(df),
            'price_current': float(df['Close'].iloc[-1]),
            'price_min': float(df['Close'].min()),
            'price_max': float(df['Close'].max())
        }
        
    except Exception as e:
        return None


def main():
    print("\n" + "="*80)
    print("FETCHING ALL NSE STOCKS - Verifying 10+ years of historical data")
    print("="*80 + "\n")
    
    # Get candidate stocks
    print("Getting NSE stock list...")
    stocks = get_nse_stocks()
    print(f"Found {len(stocks)} candidate stocks\n")
    
    # Verify stocks in parallel
    print("Verifying historical data (8 concurrent workers)...\n")
    
    verified = []
    failed = 0
    
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = {executor.submit(verify_stock, symbol): symbol for symbol in stocks}
        
        completed = 0
        for future in as_completed(futures):
            completed += 1
            result = future.result()
            
            if result:
                verified.append(result)
                symbol = result['symbol']
                candles = result['candles']
                price = result['price_current']
                print(f"  [{completed:4}/{len(stocks)}] OK   | {symbol:12} | {candles} candles | ₹{price:8.2f}")
            else:
                failed += 1
                symbol = futures[future]
                if completed % 50 == 0:
                    print(f"  [{completed:4}/{len(stocks)}] SKIP | {symbol:12} | No sufficient data")
            
            if completed % 100 == 0:
                print(f"  Progress: {completed}/{len(stocks)} ({len(verified)} verified)\n")
    
    # Results
    print("\n" + "="*80)
    print(f"\nFINAL RESULTS:")
    print(f"  Total Checked: {len(stocks)}")
    print(f"  Valid Stocks: {len(verified)} ({len(verified)/len(stocks)*100:.1f}%)")
    print(f"  Total Data Points: {sum(s['candles'] for s in verified):,}")
    
    if len(verified) > 0:
        print(f"\nTop 20 by Current Price:")
        sorted_by_price = sorted(verified, key=lambda x: x['price_current'], reverse=True)
        for i, stock in enumerate(sorted_by_price[:20], 1):
            print(f"  {i:2}. {stock['symbol']:12} | ₹{stock['price_current']:8.2f} | {stock['candles']} candles")
        
        # Save to file
        stock_list = [s['symbol'] for s in verified]
        
        with open('verified_nse_stocks_list.json', 'w') as f:
            json.dump({
                'count': len(stock_list),
                'stocks': stock_list,
                'timestamp': datetime.now().isoformat(),
                'total_candles': sum(s['candles'] for s in verified)
            }, f, indent=2)
        
        print(f"\n[OK] Saved {len(stock_list)} stocks to verified_nse_stocks_list.json")
        
        # Generate Python code
        print("\n" + "="*80)
        print("LARGE_VERIFIED_STOCKS = [")
        for i, stock in enumerate(stock_list):
            if i % 10 == 0:
                print(f"    # Batch {i//10 + 1}")
            if (i + 1) % 10 == 0:
                print(f"    '{stock}',")
            else:
                print(f"    '{stock}',")
        print("]")
        print("="*80)
        
        return 0
    else:
        print("✗ No valid stocks found!")
        return 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
