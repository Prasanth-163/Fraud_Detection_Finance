import uuid
import random
import csv
from datetime import datetime, timedelta

# Configuration
NUM_CUSTOMERS = 50
NUM_TRANSACTIONS = 10000
START_DATE = datetime.now() - timedelta(days=60)

INDIAN_NAMES = [
    "Aarav Sharma", "Vivaan Gupta", "Aditya Patel", "Vihaan Singh", "Arjun Reddy",
    "Sai Kumar", "Ishaan Iyer", "Aravind Nair", "Rahul Verma", "Ananya Rao",
    "Diya Mishra", "Priya Das", "Saanvi Joshi", "Myra Kulkarni", "Anika Choudhury",
    "Rohan Deshmukh", "Kavya Nair", "Ishan Sharma", "Sanya Malhotra", "Pranav Rao"
]

CITIES = {
    "Mumbai": (19.076, 72.877),
    "Delhi": (28.613, 77.209),
    "Bangalore": (12.971, 77.594),
    "Hyderabad": (17.385, 78.486),
    "Chennai": (13.082, 80.270)
}

CATEGORIES = ["Grocery", "Food", "Travel", "Electronics", "Luxury", "Transfer", "Bills"]
CHANNELS = ["MOBILE_APP", "WEB_PORTAL", "UPI_QR", "NET_BANKING"]

def generate_dataset():
    customers = []
    for i in range(NUM_CUSTOMERS):
        name = random.choice(INDIAN_NAMES) + f" {i}"
        city = random.choice(list(CITIES.keys()))
        customers.append({
            "id": str(uuid.uuid4()),
            "name": name,
            "avg_amt": random.uniform(500, 5000),
            "std_dev": random.uniform(100, 1000),
            "home_loc": city,
            "coords": CITIES[city],
            "device_id": str(uuid.uuid4())
        })

    receivers = []
    for i in range(100):
        is_mule = random.random() < 0.05
        receivers.append({
            "id": str(uuid.uuid4()),
            "name": f"Receiver {i}",
            "upi_id": f"rec{i}@okaxis",
            "is_mule": is_mule
        })

    transactions = []
    print(f"Generating {NUM_TRANSACTIONS} transactions...")

    for i in range(NUM_TRANSACTIONS):
        cust = random.choice(customers)
        recv = random.choice(receivers)
        
        # Decide if this is a fraud case
        fraud_type = None
        is_fraud = False
        
        chance = random.random()
        
        # 1. Normal Transaction (95%)
        if chance < 0.95:
            amount = max(10, random.normalvariate(cust["avg_amt"], cust["std_dev"]))
            timestamp = START_DATE + timedelta(seconds=random.randint(0, 5184000))
            device_id = cust["device_id"]
            lat, lon = cust["coords"]
            notes = "Payment"
        
        # 2. Behavioral Anomaly (High Amount)
        elif chance < 0.97:
            amount = cust["avg_amt"] * random.uniform(10, 50)
            timestamp = START_DATE + timedelta(seconds=random.randint(0, 5184000))
            device_id = cust["device_id"]
            lat, lon = cust["coords"]
            notes = "Urgent transfer"
            is_fraud = True
            fraud_type = "BEHAVIORAL_ANOMALY"

        # 3. Account Takeover (ATO)
        elif chance < 0.985:
            amount = random.uniform(1000, 10000)
            # High risk hour: 2 AM
            timestamp = START_DATE + timedelta(seconds=random.randint(0, 5184000))
            timestamp = timestamp.replace(hour=2, minute=random.randint(0, 59))
            device_id = str(uuid.uuid4()) # New device
            lat, lon = (cust["coords"][0] + 5, cust["coords"][1] + 5) # Different city
            notes = "Security update"
            is_fraud = True
            fraud_type = "ACCOUNT_TAKEOVER"

        # 4. Social Engineering (Scam)
        else:
            amount = random.uniform(5000, 20000)
            timestamp = START_DATE + timedelta(seconds=random.randint(0, 5184000))
            device_id = cust["device_id"]
            lat, lon = cust["coords"]
            notes = random.choice([
                "URGENT: Your KYC is expired. Pay processing fee!",
                "CONGRATULATIONS! You won 1 Crore. Pay tax to claim.",
                "Verify your account now or it will be BLOCKED."
            ])
            is_fraud = True
            fraud_type = "SOCIAL_ENGINEERING"

        transactions.append({
            "id": str(uuid.uuid4()),
            "customer_id": cust["id"],
            "device_id": device_id,
            "receiver_id": recv["id"],
            "amount": round(amount, 2),
            "merchant_name": "Merchant_" + random.choice(CATEGORIES),
            "merchant_category": random.choice(CATEGORIES),
            "channel": random.choice(CHANNELS),
            "transaction_notes": notes,
            "latitude": lat,
            "longitude": lon,
            "timestamp": timestamp.isoformat(),
            "is_fraud": is_fraud,
            "fraud_type": fraud_type
        })

    # Sort by timestamp
    transactions.sort(key=lambda x: x["timestamp"])

    # Write to CSV
    keys = transactions[0].keys()
    with open('transactions_dataset.csv', 'w', newline='') as f:
        dict_writer = csv.DictWriter(f, keys)
        dict_writer.writeheader()
        dict_writer.writerows(transactions)
    
    print(f"Dataset saved to transactions_dataset.csv with {NUM_TRANSACTIONS} rows.")

if __name__ == "__main__":
    generate_dataset()
