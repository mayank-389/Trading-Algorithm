"""
Test NewsAPI - Fetch financial news for stock trading
"""

import requests
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

NEWSAPI_KEY = os.getenv("NEWSAPI_KEY")

if not NEWSAPI_KEY or NEWSAPI_KEY == "your_newsapi_key_here":
    print("❌ ERROR: NEWSAPI_KEY not set in .env file")
    print("\nSteps to fix:")
    print("1. Go to https://newsapi.org")
    print("2. Sign up and get your API key")
    print("3. Add to .env: NEWSAPI_KEY=your_key_here")
    exit(1)

print("✅ NewsAPI Key found!")
print("=" * 70)
print("FETCHING FINANCIAL NEWS...")
print("=" * 70)

# NewsAPI endpoint for financial/business news
url = "https://newsapi.org/v2/everything"

# Search parameters for stock market news
params = {
    "q": "stock market OR trading OR nifty OR sensex OR intraday",  # Search terms
    "sortBy": "publishedAt",  # Newest first
    "language": "en",
    "apiKey": NEWSAPI_KEY,
    "pageSize": 10,  # Get top 10 news
}

try:
    print("\n📡 Connecting to NewsAPI...")
    response = requests.get(url, params=params)
    response.raise_for_status()  # Raise error if status code is not 200
    
    data = response.json()
    
    if data["status"] != "ok":
        print(f"❌ API Error: {data.get('message', 'Unknown error')}")
        exit(1)
    
    total_results = data.get("totalResults", 0)
    articles = data.get("articles", [])
    
    print(f"\n✅ Successfully fetched news!")
    print(f"📊 Total results available: {total_results}")
    print(f"📰 Showing: {len(articles)} articles\n")
    
    print("=" * 70)
    
    # Display each article
    for i, article in enumerate(articles, 1):
        print(f"\n📌 NEWS #{i}")
        print(f"Title: {article['title']}")
        print(f"Source: {article['source']['name']}")
        print(f"Published: {article['publishedAt'][:10]}")  # Just date part
        print(f"Description: {article.get('description', 'N/A')[:150]}...")
        print(f"URL: {article['url']}")
        print("-" * 70)
    
    print("\n✅ NewsAPI is working perfectly!")
    
except requests.exceptions.RequestException as e:
    print(f"❌ Network Error: {e}")
    print("\nMake sure you have internet connection")
    exit(1)
except Exception as e:
    print(f"❌ Error: {type(e).__name__}: {str(e)}")
    exit(1)
