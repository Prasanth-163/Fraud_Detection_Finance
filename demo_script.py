import httpx
import asyncio
import uuid
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

async def run_demo():
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("\n--- STEP 1: USER REGISTRATION ---")
        username = f"demo_user_{uuid.uuid4().hex[:4]}"
        reg_payload = {
            "username": username,
            "password": "password123",
            "role": "user"
        }
        res = await client.post(f"{BASE_URL}/register", json=reg_payload)
        print(f"User Created: {res.json()}")
        
        # Get Auth Token
        token_res = await client.post(f"{BASE_URL}/token", data={"username": username, "password": "password123"})
        token = token_res.json()["access_token"]
        customer_id = token_res.json()["customer_id"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get Context IDs
        ctx_res = await client.get(f"{BASE_URL}/api/customer-context/{customer_id}", headers=headers)
        ctx = ctx_res.json()
        device_id = ctx["device_id"]
        receiver_id = ctx["receiver_id"]
        
        print(f"\n--- CASE 1: DIRECT ALLOW (Small Payment) ---")
        # Amount ₹100 is < Avg ₹500. Behavior score will be low/negative.
        txn_allow = {
            "customer_id": customer_id,
            "device_id": device_id,
            "receiver_id": receiver_id,
            "amount": 100,
            "transaction_type": "UPI_PAYMENT",
            "merchant_name": "Grocery Store",
            "merchant_category": "Food",
            "channel": "MOBILE_APP",
            "transaction_notes": "Milk and eggs",
            "latitude": 19.076,
            "longitude": 72.877,
            "timestamp": datetime.now().isoformat()
        }
        res = await client.post(f"{BASE_URL}/api/transaction", json=txn_allow)
        data = res.json()
        print(f"Decision: {data['decision']} | Score: {data['risk_score']}")
        print(f"Reason: {data['reason']}")

        print(f"\n--- CASE 2: OTP (Step-up Auth) ---")
        # Amount ₹1500 is ~3x Avg ₹500. Should trigger moderate risk.
        txn_otp = txn_allow.copy()
        txn_otp["amount"] = 1500
        txn_otp["merchant_name"] = "Electronics Mall"
        txn_otp["transaction_notes"] = "Headphones"
        res = await client.post(f"{BASE_URL}/api/transaction", json=txn_otp)
        data = res.json()
        print(f"Decision: {data['decision']} | Score: {data['risk_score']}")
        print(f"Reason: {data['reason']}")

        print(f"\n--- CASE 3: BLOCK (Scam Detection) ---")
        # High amount + Scam keywords.
        txn_block = txn_allow.copy()
        txn_block["amount"] = 5000
        txn_block["merchant_name"] = "Unknown Prize Dept"
        txn_block["transaction_notes"] = "URGENT: Pay processing fee for your 1 Crore Lottery Prize"
        res = await client.post(f"{BASE_URL}/api/transaction", json=txn_block)
        data = res.json()
        print(f"Decision: {data['decision']} | Score: {data['risk_score']}")
        print(f"Reason: {data['reason']}")

        print(f"\n--- CASE 4: VELOCITY ATTACK (Repeated Payments) ---")
        print("Simulating 3 quick payments...")
        for i in range(3):
            await client.post(f"{BASE_URL}/api/transaction", json=txn_allow)
        
        # 4th payment should hit velocity limits
        res = await client.post(f"{BASE_URL}/api/transaction", json=txn_allow)
        data = res.json()
        print(f"Decision: {data['decision']} | Score: {data['risk_score']}")
        print(f"Reason: {data['reason']}")

if __name__ == "__main__":
    asyncio.run(run_demo())
