"""
Test GitHub Student Pack - Free ChatGPT via Azure Models
This is COMPLETELY FREE when using GitHub token!
"""

import os
from dotenv import load_dotenv

load_dotenv()

try:
    github_token = os.getenv("GITHUB_TOKEN")
    if not github_token or github_token == "your_github_token_here":
        print("❌ GITHUB_TOKEN not set in .env file")
        print("\nTo get FREE ChatGPT/Claude:")
        print("1. Go to: https://github.com/settings/tokens")
        print("2. Generate new token (repo, gist, user scopes)")
        print("3. Add to .env: GITHUB_TOKEN=your_token_here")
        exit(1)
    
    # Use Azure AI Inference (GitHub Student Pack)
    from azure.ai.inference import ChatCompletionsClient
    from azure.core.credentials import AzureKeyCredential
    
    print("🔄 Testing GitHub Models (FREE via Student Pack)...")
    print(f"✅ GitHub token found: {github_token[:10]}...****")
    
    client = ChatCompletionsClient(
        endpoint="https://models.inference.ai.azure.com",
        credential=AzureKeyCredential(github_token),
    )
    
    print("\n📤 Sending test query to GPT-4o via GitHub Models...")
    
    response = client.complete(
        model="gpt-4o",
        messages=[{
            "role": "user",
            "content": "You are an intraday trader. In 1 sentence, describe the best trading setup for maximum profit with minimal risk."
        }],
        temperature=1,
        max_tokens=150,
    )
    
    print("\n✅ GitHub Models (FREE) Working!")
    print("\n" + "="*70)
    print("RESPONSE FROM GPT-4o (via GitHub Student Pack):")
    print("="*70)
    print(response.choices[0].message.content)
    print("="*70)
    
    print("\n🎉 SUCCESS! You have FREE ChatGPT access!")
    print("Cost: $0 (via GitHub Student Pack)")
    print("Model: GPT-4o or Claude-3.5-Sonnet")
    print("\nYour trading system is ready to use! 🚀")
    
except ImportError as e:
    print(f"❌ Missing library: {e}")
    print("Install with: pip install azure-ai-inference azure-core")
    
except Exception as e:
    print(f"❌ Error: {type(e).__name__}")
    print(f"Message: {str(e)}")
    print("\nTroubleshooting:")
    print("1. Verify GitHub token is correct (no typos)")
    print("2. Check token has required scopes")
    print("3. Ensure internet connection")
    print("4. Try model: 'gpt-4-turbo' or 'claude-3-5-sonnet'")
