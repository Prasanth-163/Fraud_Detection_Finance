import os
import redis
import google.generativeai as genai
from sqlalchemy import create_engine
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

def test_supabase():
    print("Testing Supabase (PostgreSQL)...")
    try:
        engine = create_engine(os.getenv("DATABASE_URL"))
        with engine.connect() as conn:
            print("✅ Supabase Connected!")
    except Exception as e:
        print(f"❌ Supabase Failed: {e}")

def test_redis():
    print("\nTesting Redis Cloud...")
    try:
        r = redis.from_url(os.getenv("REDIS_URL"), decode_responses=True)
        r.ping()
        print("✅ Redis Connected!")
    except Exception as e:
        print(f"❌ Redis Failed: {e}")

def test_neo4j():
    print("\nTesting Neo4j AuraDB...")
    try:
        driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI"), 
            auth=(os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
        )
        driver.verify_connectivity()
        print("✅ Neo4j Connected!")
        driver.close()
    except Exception as e:
        print(f"❌ Neo4j Failed: {e}")

def test_gemini():
    print("\nTesting Gemini API...")
    try:
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content("Hello")
        if response.text:
            print("✅ Gemini API Working!")
    except Exception as e:
        print(f"❌ Gemini Failed: {e}")

if __name__ == "__main__":
    test_supabase()
    test_redis()
    test_neo4j()
    test_gemini()
