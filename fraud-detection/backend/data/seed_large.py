import sys
import os
import csv
import uuid
from datetime import datetime
import random

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.supabase_client import SessionLocal, engine, Base
from models.db_models import Customer, Device, Receiver, DBTransaction, VelocityLog, AgentWeight

def seed_large():
    print("Starting large-scale seeding...")
    db = SessionLocal()
    
    # Reset Database
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    # 1. Load from CSV
    customers_map = {}
    devices_map = {}
    receivers_map = {}
    
    csv_path = 'transactions_dataset.csv'
    if not os.path.exists(csv_path):
        print(f"Error: {csv_path} not found.")
        return

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print(f"Loading {len(rows)} records...")

    # Unique Entities
    for row in rows:
        cid = row['customer_id']
        did = row['device_id']
        rid = row['receiver_id']
        
        if cid not in customers_map:
            customers_map[cid] = Customer(
                id=cid,
                name=f"Customer_{cid[:4]}",
                avg_txn_amount=random.uniform(1000, 5000),
                std_dev_amount=random.uniform(200, 800),
                home_location=random.choice(["Mumbai", "Delhi", "Bangalore"]),
                usual_hours=[9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
                usual_merchant_categories=["Grocery", "Food", "Electronics"]
            )
            db.add(customers_map[cid])

        if did not in devices_map:
            devices_map[did] = Device(
                id=did,
                customer_id=cid,
                device_fingerprint=f"fp_{did[:8]}",
                is_trusted=True
            )
            db.add(devices_map[did])

        if rid not in receivers_map:
            receivers_map[rid] = Receiver(
                id=rid,
                upi_id=f"user_{rid[:4]}@upi",
                name=f"Receiver_{rid[:4]}",
                is_known_mule=random.random() < 0.05
            )
            db.add(receivers_map[rid])

    db.commit()
    print("Entities seeded. Loading transactions...")

    # 2. Load Transactions
    batch = []
    for i, row in enumerate(rows):
        txn = DBTransaction(
            id=row['id'],
            customer_id=row['customer_id'],
            device_id=row['device_id'],
            receiver_id=row['receiver_id'],
            amount=float(row['amount']),
            merchant_name=row['merchant_name'],
            merchant_category=row['merchant_category'],
            channel=row['channel'],
            transaction_notes=row['transaction_notes'],
            latitude=float(row['latitude']),
            longitude=float(row['longitude']),
            timestamp=datetime.fromisoformat(row['timestamp']),
            is_fraud=row['is_fraud'] == 'True',
            fraud_type=row['fraud_type'] if row['fraud_type'] != '' else None,
            final_decision="BLOCK" if row['is_fraud'] == 'True' else "ALLOW",
            fusion_score=random.uniform(80, 100) if row['is_fraud'] == 'True' else random.uniform(0, 20)
        )
        batch.append(txn)
        
        if len(batch) >= 500:
            db.bulk_save_objects(batch)
            db.commit()
            batch = []
            print(f"Processed {i+1} transactions...")

    if batch:
        db.bulk_save_objects(batch)
        db.commit()

    # 3. Seed Agent Weights
    agents = [
        ("transaction_agent", 0.3),
        ("velocity_agent", 0.1),
        ("behavior_agent", 0.2),
        ("scam_agent", 0.15),
        ("graph_agent", 0.15),
        ("ato_agent", 0.1)
    ]
    for name, weight in agents:
        db.add(AgentWeight(agent_name=name, weight=weight))
    
    db.commit()
    print("Large-scale seeding completed successfully!")
    db.close()

if __name__ == "__main__":
    seed_large()
