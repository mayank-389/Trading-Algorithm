"""
Test OpenAI API integration for trading system
"""

import os
from dotenv import load_dotenv

load_dotenv()

try:
    from openai import OpenAI
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_key_here":
        print("❌ OPENAI_API_KEY not set in .env file")
        print("\nTo fix:")
        print("1. Get API key from: https://platform.openai.com/api-keys")
        print("2. Add to .env file:")
        print("   OPENAI_API_KEY=sk-your_actual_key_here")
        exit(1)
    
    print("🔄 Testing OpenAI ChatGPT API connection...")
    print(f"✅ API key found: {api_key[:10]}...****")
    
    client = OpenAI(api_key=api_key)
    
    # Test API call
    response = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=150,
        messages=[{
            "role": "user",
            "content": "You are an intraday trader. In 1-2 sentences, describe the best intraday trading setup with volume + breakout."
        }]
    )
    
    print("\n✅ OpenAI API Working!")
    print("\n" + "="*70)
    print("RESPONSE FROM GPT-4o:")
    print("="*70)
    print(response.choices[0].message.content)
    print("="*70)
    
    print("\n✅ All systems ready for trading!")
    
except ImportError as e:
    print(f"❌ Missing library: {e}")
    print("Install with: pip install openai")
    
except Exception as e:
    print(f"❌ Error: {type(e).__name__}: {str(e)}")
    print("\nPossible issues:")
    print("1. Invalid API key in .env")
    print("2. API key rate limited or quota exceeded")
    print("3. Network connectivity issue")
    print("4. Model 'gpt-4o' not available (try 'gpt-4-turbo' or 'gpt-3.5-turbo')")
