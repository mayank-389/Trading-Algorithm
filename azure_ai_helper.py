"""
Azure AI Models Helper - Correct API format for GitHub Student Pack
"""

from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential
import os
from dotenv import load_dotenv

load_dotenv()

class AzureAIHelper:
    """Helper to call Azure AI Inference (GitHub Models) with correct format"""
    
    def __init__(self):
        github_token = os.getenv("GITHUB_TOKEN")
        if not github_token:
            raise ValueError("GITHUB_TOKEN not configured in .env")
        
        self.client = ChatCompletionsClient(
            endpoint="https://models.inference.ai.azure.com",
            credential=AzureKeyCredential(github_token),
        )
    
    def chat(self, prompt, system_prompt="", model="gpt-4o", max_tokens=1000):
        """
        Send a chat request to Azure AI Models
        
        Args:
            prompt: User message
            system_prompt: System instruction (optional)
            model: Model to use (gpt-4o, claude-3-5-sonnet, etc)
            max_tokens: Max response length
            
        Returns:
            Response text
        """
        try:
            messages = []
            
            # Add system message if provided
            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })
            
            # Add user message
            messages.append({
                "role": "user",
                "content": prompt
            })
            
            # Call Azure API
            response = self.client.complete(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=1  # Required for some models
            )
            
            # Extract response text
            if hasattr(response, 'choices') and response.choices:
                return response.choices[0].message.content
            
            return "No response received"
            
        except Exception as e:
            print(f"❌ Azure API Error: {e}")
            return None


# Usage example:
if __name__ == "__main__":
    try:
        ai = AzureAIHelper()
        
        # Test simple query
        response = ai.chat(
            prompt="What is intraday trading?",
            system_prompt="You are a trading expert",
            model="gpt-4o",
            max_tokens=200
        )
        
        print("Response:", response)
        
    except Exception as e:
        print(f"Error: {e}")
