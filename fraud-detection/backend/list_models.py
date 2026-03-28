import os
import asyncio
import httpx
from dotenv import load_dotenv

load_dotenv()

async def list_models():
    api_key = os.getenv("GEMINI_API_KEY")
    api_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    
    print(f"Listing models via {api_url.split('=')[0]}...")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(api_url)
            response.raise_for_status()
            data = response.json()
            for model in data.get('models', []):
                print(f"- {model['name']} ({model['displayName']})")
    except Exception as e:
        print(f"❌ Failed: {e}")
        if hasattr(e, 'response'):
            print(f"Response content: {e.response.text}")

if __name__ == "__main__":
    asyncio.run(list_models())
