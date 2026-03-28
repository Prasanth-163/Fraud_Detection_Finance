import os
import redis
import asyncio
from supabase import create_client
from neo4j import GraphDatabase
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

async def test_connections():
    print("🔍 Testing Cloud Infrastructure...")
    
    # 1. Supabase
    try:
        supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
        print("✅ Supabase: Connected")
    except Exception as e:
        print(f"❌ Supabase: Failed - {e}")

    # 2. Redis
    try:
        r = redis.from_url(os.getenv("REDIS_URL"), decode_responses=True)
        r.ping()
        print("✅ Redis: Connected")
    except Exception as e:
        print(f"❌ Redis: Failed - {e}")

    # 3. Neo4j
    try:
        driver = GraphDatabase.driver(os.getenv("NEO4J_URI"), auth=("neo4j", os.getenv("NEO4J_PASSWORD")))
        driver.verify_connectivity()
        print("✅ Neo4j: Connected")
        driver.close()
    except Exception as e:
        print(f"❌ Neo4j: Failed - {e}")

    # 4. Gemini
    try:
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content("Ping")
        if response.text:
            print("✅ Gemini: Connected")
    except Exception as e:
        print(f"❌ Gemini: Failed - {e}")

if __name__ == "__main__":
    asyncio.run(test_connections())
