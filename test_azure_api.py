from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential
from dotenv import load_dotenv
import os

load_dotenv()

try:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("Error: GITHUB_TOKEN environment variable not set")
        print("Please add GITHUB_TOKEN to your .env file or set it as an environment variable")
        print("Get your GitHub token from: https://github.com/settings/tokens")
        exit(1)
    
    print("Initializing Azure AI Client...")
    client = ChatCompletionsClient(
        endpoint="https://models.inference.ai.azure.com",
        credential=AzureKeyCredential(token),
    )

    print("Sending query to Azure AI...")
    response = client.complete(
        model="gpt-4",
        messages=[
            {"role": "user", "content": "Give me best intraday stock today"}
        ],
    )

    print("Response received:")
    print(response.choices[0].message["content"])
except Exception as e:
    print(f"Error: {type(e).__name__}: {str(e)}")
    import traceback
    traceback.print_exc()
