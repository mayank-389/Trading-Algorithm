"""
News Monitor & Sentiment Analysis
Tracks real-time news and market sentiment
"""

import requests
import logging
from datetime import datetime, timedelta
from config import NEWSAPI_KEY, FINNHUB_API_KEY
from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsMonitor:
    def __init__(self):
        self.newsapi_key = NEWSAPI_KEY
        self.finnhub_key = FINNHUB_API_KEY
        github_token = os.getenv("GITHUB_TOKEN")
        if not github_token:
            raise ValueError("GITHUB_TOKEN not set in .env")
        self.client = ChatCompletionsClient(
            endpoint="https://models.inference.ai.azure.com",
            credential=AzureKeyCredential(github_token),
        )
        self.news_cache = []
    
    def get_stock_news(self, query, days=1):
        """Fetch news from NewsAPI"""
        try:
            from_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            
            url = "https://newsapi.org/v2/everything"
            params = {
                "q": query,
                "from": from_date,
                "sortBy": "publishedAt",
                "language": "en",
                "apiKey": self.newsapi_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            articles = []
            for article in data.get("articles", [])[:10]:  # Top 10
                articles.append({
                    'title': article['title'],
                    'description': article['description'],
                    'source': article['source']['name'],
                    'url': article['url'],
                    'publishedAt': article['publishedAt']
                })
            
            return articles
        except Exception as e:
            logger.error(f"NewsAPI error: {e}")
            return []
    
    def get_finnhub_news(self, symbol):
        """Fetch news from Finnhub"""
        try:
            url = f"https://finnhub.io/api/v1/company-news"
            params = {
                "symbol": symbol,
                "from": (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"),
                "to": datetime.now().strftime("%Y-%m-%d"),
                "token": self.finnhub_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            news = []
            for item in data[:10]:  # Top 10
                news.append({
                    'headline': item.get('headline'),
                    'summary': item.get('summary'),
                    'url': item.get('url'),
                    'datetime': datetime.fromtimestamp(item.get('datetime', 0))
                })
            
            return news
        except Exception as e:
            logger.error(f"Finnhub error: {e}")
            return []
    
    def analyze_sentiment_with_ai(self, news_items):
        """Use AI to analyze news sentiment following professional trading rules"""
        try:
            news_text = "\n".join([
                f"- {item.get('title', item.get('headline'))}: {item.get('description', item.get('summary'))}"
                for item in news_items[:15]
            ])
            
            prompt = f"""Analyze stock news for PROFESSIONAL INTRADAY TRADING:

NEWS ITEMS:
{news_text}

ANALYSIS REQUIRED:
1. OVERALL SENTIMENT
   - BULLISH (Strong buy signal)
   - NEUTRAL (No clear direction)
   - BEARISH (Strong sell signal)

2. KEY CATALYSTS
   - What news could move price >₹100 intraday?
   - How strong is this catalyst?

3. IMPACT ASSESSMENT
   - Pre-market gap expected? (UP/DOWN)
   - Breakout probability? (HIGH/MEDIUM/LOW)
   - Volume expectation? (Normal/Spike)

4. RISK FACTORS
   - Any reasons to avoid this stock?
   - Counter-catalyst risks?

5. TRADING ASSESSMENT
   - Setup quality (STRONG/MODERATE/WEAK)
   - Confidence level (0-100%)

Format:
SENTIMENT: [BULLISH/NEUTRAL/BEARISH]
CATALYST STRENGTH: [strength description]
EXPECTED GAP: [direction and ±%]
BREAKOUT PROBABILITY: [HIGH/MEDIUM/LOW]
VOLUME SPIKE: [YES/NO - likely]
RISK LEVEL: [LOW/MEDIUM/HIGH]
OVERALL SCORE: [0-100%]

Be professional. Filter out weak news."""
            
            response = self.client.complete(
                model="gpt-4o",
                max_tokens=800,
                system="""You are a professional financial news analyst for intraday trading.
Evaluate news impact for short-term price moves (0-5% swings).
Focus on catalysts that could trigger volume spikes and breakouts.
Ignore noise, focus on MATERIAL news.
Think like a professional trader, not a commentator.""",
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"AI sentiment analysis failed: {e}")
            return None
    
    def monitor_sector_trends(self):
        """Monitor trends across sectors"""
        try:
            sectors = ["IT", "Banking", "Auto", "Pharma", "Energy", "FMCG"]
            trends = {}
            
            for sector in sectors:
                news = self.get_stock_news(f"NSE {sector} stocks", days=1)
                if news:
                    sentiment = "Analyzing..."
                    trends[sector] = {
                        'news_count': len(news),
                        'latest': news[0].get('title', 'N/A'),
                        'sentiment': sentiment
                    }
            
            return trends
        except Exception as e:
            logger.error(f"Sector monitoring failed: {e}")
            return {}
    
    def get_market_pulse(self):
        """Get overall market sentiment"""
        try:
            # Fetch general market news
            market_news = self.get_stock_news("Indian stock market NSE", days=1)
            
            # Analyze with AI
            if market_news:
                pulse = self.analyze_sentiment_with_ai(market_news)
                return pulse
            return "Unable to analyze market pulse"
            
        except Exception as e:
            logger.error(f"Market pulse failed: {e}")
            return None
    
    def watch_stock(self, symbol):
        """Watch specific stock for news"""
        try:
            news = self.get_finnhub_news(symbol)
            sentiment = self.analyze_sentiment_with_ai(news) if news else "No recent news"
            
            return {
                'symbol': symbol,
                'news_count': len(news),
                'latest_news': news[0] if news else None,
                'sentiment': sentiment
            }
        except Exception as e:
            logger.error(f"Stock watch failed: {e}")
            return None


# Test monitor
if __name__ == "__main__":
    monitor = NewsMonitor()
    
    print("\n" + "="*60)
    print("MARKET PULSE")
    print("="*60)
    pulse = monitor.get_market_pulse()
    print(pulse)
    
    print("\n" + "="*60)
    print("TRACKING RELIANCE")
    print("="*60)
    watch = monitor.watch_stock("RELIANCE")
    print(watch)
