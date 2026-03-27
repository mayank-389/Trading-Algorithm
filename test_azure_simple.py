"""
Quick test to verify GitHub Models API works correctly
"""

import os
from dotenv import load_dotenv

load_dotenv()

github_token = os.getenv("GITHUB_TOKEN")

if not github_token or github_token == "your_github_token":
    print("❌ GITHUB_TOKEN not set in .env")
    print("Please add your GitHub token first")
else:
    try:
        from azure.ai.inference import ChatCompletionsClient
        from azure.core.credentials import AzureKeyCredential
        
        client = ChatCompletionsClient(
            endpoint="https://models.inference.ai.azure.com",
            credential=AzureKeyCredential(github_token),
        )
        
        print("✅ Testing GitHub Models (GPT-4o)...")
        
        # Simple test - just messages, no system parameter
        response = client.complete(
            model="gpt-4o",
            messages=[
                {"role": "user", "content": "You are a professional trader. In 1 sentence, what is a good intraday setup?"}
            ],
            max_tokens=100,
            temperature=1
        )
        
        print("\n✅ SUCCESS!")
        print("Response:", response.choices[0].message.content)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure GITHUB_TOKEN is correct in .env")
        print("2. Token must have repo, gist, user scopes")
        print("3. Try: pip install --upgrade azure-ai-inference")
