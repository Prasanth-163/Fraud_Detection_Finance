import requests
import time
import json

BASE_URL = "http://localhost:8000/api"

CID = "5aa86e5c-7807-4302-8771-3ccf868ccc8d"
DID = "5f445ac6-4982-44b4-af10-fc9815db0c4e"
RID = "e93d4b49-df50-4bc1-ae27-e3a63e9ad693"
MULE_ID = "253705bc-e6c6-4846-a495-804326e51113"

def test_scenario(name, payload):
    print(f"\n🚀 Scenario: {name}")
    try:
        response = requests.post(f"{BASE_URL}/transaction", json=payload)
        response.raise_for_status()
        result = response.json()
        print(f"Decision: {result['decision']}")
        print(f"Risk Score: {result['risk_score']}")
        print(f"Reason: {result['reason']}")
        return result
    except Exception as e:
        print(f"❌ Error in {name}: {e}")
        if hasattr(e, 'response') and e.response:
            print(f"Response: {e.response.text}")
        return None

if __name__ == "__main__":
    # Wait for server
    time.sleep(3)

    # 1. Normal Transaction
    test_scenario("Normal - Low Amount", {
        "customer_id": CID,
        "device_id": DID,
        "receiver_id": RID,
        "amount": 450.0,
        "merchant_name": "Local Grocery",
        "merchant_category": "Grocery",
        "channel": "UPI",
        "transaction_notes": "Milk and bread",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "timestamp": "2026-03-26T10:00:00"
    })

    # 2. High Amount (Behavioral Anomaly)
    test_scenario("Behavioral - High Amount", {
        "customer_id": CID,
        "device_id": DID,
        "receiver_id": RID,
        "amount": 85000.0,
        "merchant_name": "Luxury Watches",
        "merchant_category": "Luxury",
        "channel": "UPI",
        "transaction_notes": "Gift",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "timestamp": "2026-03-26T10:05:00"
    })

    # 3. Scam (Social Engineering)
    test_scenario("Scam - URGENT KYC", {
        "customer_id": CID,
        "device_id": DID,
        "receiver_id": MULE_ID,
        "amount": 25000.0,
        "merchant_name": "KYC Services",
        "merchant_category": "Finance",
        "channel": "UPI",
        "transaction_notes": "URGENT: UPDATE YOUR KYC NOW OR ACCOUNT BLOCKED",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "timestamp": "2026-03-26T10:10:00"
    })

    # 4. Velocity Attack (Spamming txns)
    print("\n🚀 Scenario: Velocity Attack")
    for i in range(5):
        print(f"Sending txn {i+1}...")
        test_scenario(f"Velocity {i+1}", {
            "customer_id": CID,
            "device_id": DID,
            "receiver_id": RID,
            "amount": 100.0,
            "merchant_name": f"Small Shop {i}",
            "merchant_category": "Food",
            "channel": "UPI",
            "transaction_notes": f"Coffee {i}",
            "latitude": 19.0760,
            "longitude": 72.8777,
            "timestamp": "2026-03-26T10:15:00"
        })
        time.sleep(0.5)
