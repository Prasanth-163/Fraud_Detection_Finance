import os
import asyncio
import httpx
from dotenv import load_dotenv

load_dotenv()

async def test_gemini_direct():
    api_key = os.getenv("GEMINI_API_KEY")
    api_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={api_key}"
    
    payload = {
        "contents": [{
            "parts": [{"text": "Hello, this is a test of the Gemini API via direct HTTP call."}]
        }]
    }
    
    print(f"Testing Gemini API at {api_url.split('=')[0]}...")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(api_url, json=payload)
            response.raise_for_status()
            data = response.json()
            text = data['candidates'][0]['content']['parts'][0]['text']
            print(f"✅ Gemini Response: {text}")
    except Exception as e:
        print(f"❌ Gemini Failed: {e}")
        if hasattr(e, 'response'):
            print(f"Response content: {e.response.text}")

if __name__ == "__main__":
    asyncio.run(test_gemini_direct())
