"""
Testing & Example Module
Test individual components before running the full system
"""

import os
import sys

# Make sure we can import our modules
sys.path.insert(0, os.path.dirname(__file__))

def test_imports():
    """Test if all imports work"""
    print("\n" + "="*60)
    print("TESTING IMPORTS")
    print("="*60)
    
    try:
        print("Importing config...", end=" ")
        import config
        print("✅")
    except Exception as e:
        print(f"❌ {e}")
    
    try:
        print("Importing zerodha_connector...", end=" ")
        from zerodha_connector import zerodha
        print("✅")
    except Exception as e:
        print(f"❌ {e}")
    
    try:
        print("Importing stock_screener...", end=" ")
        from stock_screener import AIStockScreener
        print("✅")
    except Exception as e:
        print(f"❌ {e}")
    
    try:
        print("Importing news_monitor...", end=" ")
        from news_monitor import NewsMonitor
        print("✅")
    except Exception as e:
        print(f"❌ {e}")
    
    try:
        print("Importing chart_analyzer...", end=" ")
        from chart_analyzer import ChartAnalyzer
        print("✅")
    except Exception as e:
        print(f"❌ {e}")
    
    try:
        print("Importing trend_detector...", end=" ")
        from trend_detector import TrendDetector
        print("✅")
    except Exception as e:
        print(f"❌ {e}")


def test_zerodha():
    """Test Zerodha connection"""
    print("\n" + "="*60)
    print("TESTING ZERODHA CONNECTION")
    print("="*60)
    
    try:
        from zerodha_connector import zerodha
        
        print("\nAttempting to connect...")
        is_connected = zerodha.connect()
        
        if is_connected:
            print("✅ Connected to Zerodha!")
            profile = zerodha.get_account_details()
            if profile:
                print(f"Account Email: {profile.get('email')}")
        else:
            print("⚠️ Not connected. Need authentication.")
            print(f"Login URL: {zerodha.get_login_url()}")
            print("\nSteps:")
            print("1. Click the URL above")
            print("2. Login with your Zerodha credentials")
            print("3. You'll see a redirect with 'request_token=xxxxx'")
            print("4. Copy that token and run:")
            print("   zerodha.generate_session('xxxxx')")
    except Exception as e:
        print(f"❌ Error: {e}")


def test_screener():
    """Test stock screener"""
    print("\n" + "="*60)
    print("TESTING STOCK SCREENER")
    print("="*60)
    
    try:
        from stock_screener import AIStockScreener
        
        print("\nInitializing screener...")
        screener = AIStockScreener()
        
        print("Fetching market data (this may take 1 min)...")
        market_data = screener.get_market_data()
        
        if not market_data.empty:
            print(f"✅ Got data for {len(market_data)} stocks")
            print("\nSample Data:")
            print(market_data.head())
        else:
            print("❌ No data retrieved")
    except Exception as e:
        print(f"❌ Error: {e}")


def test_news_monitor():
    """Test news monitoring"""
    print("\n" + "="*60)
    print("TESTING NEWS MONITOR")
    print("="*60)
    
    try:
        from news_monitor import NewsMonitor
        
        print("\nInitializing news monitor...")
        monitor = NewsMonitor()
        
        print("Fetching news (testing API keys)...")
        news = monitor.get_stock_news("RELIANCE India stock", days=1)
        
        if news:
            print(f"✅ Retrieved {len(news)} news articles")
            print(f"\nFirst article:")
            print(f"  Title: {news[0].get('title')}")
            print(f"  Source: {news[0].get('source')}")
        else:
            print("❌ No news retrieved. Check API keys.")
    except Exception as e:
        print(f"❌ Error: {e}")


def test_chart_analyzer():
    """Test chart analyzer"""
    print("\n" + "="*60)
    print("TESTING CHART ANALYZER")
    print("="*60)
    
    try:
        from chart_analyzer import ChartAnalyzer
        import yfinance as yf
        
        print("\nInitializing analyzer...")
        analyzer = ChartAnalyzer()
        
        print("Fetching OHLC data for RELIANCE...")
        df = analyzer.fetch_ohlc('RELIANCE', period='5d', interval='15m')
        
        if df is not None and not df.empty:
            print(f"✅ Got {len(df)} candles")
            
            print("\nCalculating indicators...")
            df = analyzer.calculate_indicators(df)
            
            latest = df.iloc[-1]
            print(f"✅ Latest price: ₹{latest['Close']:.2f}")
            print(f"   RSI: {latest['RSI']:.2f}")
            print(f"   MACD: {latest['MACD']:.4f}")
            
            print("\nDetecting patterns...")
            patterns = analyzer.detect_patterns(df)
            for p in patterns:
                print(f"  {p}")
        else:
            print("❌ No data retrieved")
    except Exception as e:
        print(f"❌ Error: {e}")


def test_ai_components():
    """Test AI and API connectivity"""
    print("\n" + "="*60)
    print("TESTING AI & API CONNECTIVITY")
    print("="*60)
    
    try:
        from azure.ai.inference import ChatCompletionsClient
        from azure.core.credentials import AzureKeyCredential
        from config import GITHUB_TOKEN
        
        print("\nChecking GitHub Token...")
        if GITHUB_TOKEN == "your_github_token" or not GITHUB_TOKEN:
            print("❌ GITHUB_TOKEN not configured in .env")
            return
        
        print("✅ GitHub token found")
        
        print("\nTesting GitHub Models (GPT-4o) connection...")
        client = ChatCompletionsClient(
            endpoint="https://models.inference.ai.azure.com",
            credential=AzureKeyCredential(GITHUB_TOKEN),
        )
        
        response = client.complete(
            model="gpt-4o",
            max_tokens=100,
            messages=[{
                "role": "user",
                "content": "You are a trading expert. Respond with 1 sentence about intraday trading."
            }]
        )
        
        print("✅ GitHub Models API working!")
        print(f"Response: {response.choices[0].message.content[:100]}...")
    
    except Exception as e:
        print(f"❌ Error: {e}")


def full_demo():
    """Run a full analysis demo"""
    print("\n" + "="*60)
    print("FULL DEMO: Analyze RELIANCE")
    print("="*60)
    
    try:
        from stock_screener import AIStockScreener
        from chart_analyzer import ChartAnalyzer
        from news_monitor import NewsMonitor
        
        symbol = "RELIANCE"
        
        print(f"\n1. Analyzing {symbol} chart...")
        analyzer = ChartAnalyzer()
        chart_result = analyzer.full_analysis(symbol)
        
        if chart_result:
            print(f"   Price: ₹{chart_result['current_price']:.2f}")
            print(f"   Patterns: {', '.join(chart_result['patterns'][:2])}")
        
        print(f"\n2. Checking news sentiment...")
        monitor = NewsMonitor()
        news = monitor.watch_stock(symbol)
        if news:
            print(f"   News found: {news['news_count']} articles")
        
        print(f"\n✅ Full analysis complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("  AI TRADING SYSTEM - COMPONENT TESTS")
    print("="*70)
    
    print("\nSelect test to run:")
    print("1. Test all imports")
    print("2. Test Zerodha connection")
    print("3. Test stock screener")
    print("4. Test news monitor")
    print("5. Test chart analyzer")
    print("6. Test AI components")
    print("7. Full demo (analyze RELIANCE)")
    print("8. Run all tests")
    print("0. Exit")
    
    choice = input("\nSelect (0-8): ").strip()
    
    if choice == "1":
        test_imports()
    elif choice == "2":
        test_zerodha()
    elif choice == "3":
        test_screener()
    elif choice == "4":
        test_news_monitor()
    elif choice == "5":
        test_chart_analyzer()
    elif choice == "6":
        test_ai_components()
    elif choice == "7":
        full_demo()
    elif choice == "8":
        test_imports()
        test_zerodha()
        test_ai_components()
        test_news_monitor()
        test_chart_analyzer()
        test_screener()
        print("\n✅ All tests completed!")
    elif choice == "0":
        print("Exiting...")
    else:
        print("Invalid choice")


if __name__ == "__main__":
    main()
