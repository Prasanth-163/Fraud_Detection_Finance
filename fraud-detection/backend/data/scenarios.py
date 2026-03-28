import httpx
import asyncio
import uuid
from datetime import datetime

API_URL = "http://localhost:8000/api/transaction"

# These IDs are fetched from the fresh seeded database
CUSTOMER_ID = "8aaf46e6-b33e-489a-b9cd-18ad5daec1fb"
DEVICE_ID = "cb846a13-950e-47f8-ae22-d1e98489f916"
RECEIVER_ID = "059eb045-70cf-4bc8-9a6d-d17a639a72b9"
SCAMMER_ID = "09552c33-f293-400c-8186-d1e63ffb6aae"

async def run_scenarios():
    async with httpx.AsyncClient(timeout=10.0) as client:
        scenarios = [
            {
                "name": "1. Normal Transaction (Expected: ALLOW)",
                "payload": {
                    "customer_id": CUSTOMER_ID,
                    "device_id": DEVICE_ID,
                    "receiver_id": RECEIVER_ID,
                    "amount": 500,
                    "transaction_type": "UPI_PAYMENT",
                    "merchant_name": "Kirana Store",
                    "merchant_category": "Grocery",
                    "channel": "MOBILE_APP",
                    "transaction_notes": "Milk and bread",
                    "latitude": 19.076,
                    "longitude": 72.877,
                    "timestamp": datetime.utcnow().isoformat()
                }
            },
            {
                "name": "2. Social Engineering Scam (Expected: BLOCK - SOCIAL_ENGINEERING)",
                "payload": {
                    "customer_id": CUSTOMER_ID,
                    "device_id": DEVICE_ID,
                    "receiver_id": SCAMMER_ID,
                    "amount": 25000,
                    "transaction_type": "UPI_PAYMENT",
                    "merchant_name": "Unknown",
                    "merchant_category": "Transfer",
                    "channel": "MOBILE_APP",
                    "transaction_notes": "URGENT: Your KYC is expired. Pay processing fee now to avoid block!",
                    "latitude": 19.076,
                    "longitude": 72.877,
                    "timestamp": datetime.utcnow().isoformat()
                }
            },
            {
                "name": "3. Account Takeover (Expected: OTP or BLOCK - ACCOUNT_TAKEOVER)",
                "payload": {
                    "customer_id": CUSTOMER_ID,
                    "device_id": str(uuid.uuid4()), # NEW DEVICE
                    "receiver_id": RECEIVER_ID,
                    "amount": 5000,
                    "transaction_type": "UPI_PAYMENT",
                    "merchant_name": "Apple Store",
                    "merchant_category": "Electronics",
                    "channel": "MOBILE_APP",
                    "transaction_notes": "Purchase",
                    "latitude": 28.613, # NEW LOCATION (Delhi)
                    "longitude": 77.209,
                    "timestamp": "2026-03-25T03:00:00Z" # 3 AM
                }
            },
            {
                "name": "4. Behavioral Anomaly (Expected: FLAG - BEHAVIORAL_ANOMALY)",
                "payload": {
                    "customer_id": CUSTOMER_ID,
                    "device_id": DEVICE_ID,
                    "receiver_id": RECEIVER_ID,
                    "amount": 95000, # WAY OVER AVG
                    "transaction_type": "UPI_PAYMENT",
                    "merchant_name": "Jewellery Store",
                    "merchant_category": "Luxury",
                    "channel": "MOBILE_APP",
                    "transaction_notes": "Gold purchase",
                    "latitude": 19.076,
                    "longitude": 72.877,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        ]

        for scenario in scenarios:
            print(f"\nRunning {scenario['name']}...")
            try:
                response = await client.post(API_URL, json=scenario['payload'])
                if response.status_code != 200:
                    print(f"  Error {response.status_code}: {response.text}")
                    continue
                res_data = response.json()
                print(f"  Decision: {res_data['decision']}")
                print(f"  Score: {res_data['risk_score']}")
                print(f"  Fraud Type: {res_data.get('fraud_type')}")
                print(f"  Reason: {res_data['reason']}")
            except Exception as e:
                print(f"  Error: {e}")

if __name__ == "__main__":
    asyncio.run(run_scenarios())
