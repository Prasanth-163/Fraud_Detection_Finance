import sys
import os
import csv
import uuid
import time
from datetime import datetime
import random
from tqdm import tqdm

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.supabase_client import SessionLocal, engine, Base
from models.db_models import Customer, Device, Receiver, DBTransaction, VelocityLog, AgentWeight
from db.neo4j_client import neo4j_client
from db.redis_client import redis_client

def seed_cloud():
    print("🚀 Starting Cloud Seeding (Supabase + Neo4j + Redis)...")
    db = SessionLocal()
    
    # Reset SQL Database (Careful: This drops all cloud tables!)
    print("Recreating Supabase tables...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    # Reset Neo4j
    if neo4j_client.driver:
        print("Clearing Neo4j data...")
        with neo4j_client.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")

    # 1. Load CSV
    csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'transactions_dataset.csv')
    if not os.path.exists(csv_path):
        # Check root too
        csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'transactions_dataset.csv')
    
    if not os.path.exists(csv_path):
        print(f"❌ Error: {csv_path} not found.")
        return

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print(f"📦 Loaded {len(rows)} records from CSV.")

    customers_map = {}
    devices_map = {}
    receivers_map = {}
    
    # 2. Extract Unique Entities
    print("Extracting unique entities...")
    for row in rows:
        cid = row['customer_id']
        did = row['device_id']
        rid = row['receiver_id']
        
        if cid not in customers_map:
            customers_map[cid] = {
                "id": cid,
                "name": f"Customer_{cid[:4]}",
                "avg_txn_amount": random.uniform(1000, 5000),
                "std_dev_amount": random.uniform(200, 800),
                "home_location": random.choice(["Mumbai", "Delhi", "Bangalore"]),
                "usual_hours": [9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
                "usual_merchant_categories": ["Grocery", "Food", "Electronics"]
            }

        if did not in devices_map:
            devices_map[did] = {
                "id": did,
                "customer_id": cid,
                "device_fingerprint": f"fp_{did[:8]}",
                "is_trusted": True
            }

        if rid not in receivers_map:
            receivers_map[rid] = {
                "id": rid,
                "upi_id": f"user_{rid[:4]}@upi",
                "name": f"Receiver_{rid[:4]}",
                "is_known_mule": random.random() < 0.05
            }

    # 3. Batch Push to Supabase
    print("Pushing Customers to Supabase...")
    for cid, data in customers_map.items():
        db.add(Customer(**data))
    db.commit()

    print("Pushing Devices to Supabase...")
    for did, data in devices_map.items():
        db.add(Device(**data))
    db.commit()

    print("Pushing Receivers to Supabase...")
    for rid, data in receivers_map.items():
        db.add(Receiver(**data))
    db.commit()

    # 4. Batch Push to Neo4j
    if neo4j_client.driver:
        print("Pushing Entities to Neo4j...")
        with neo4j_client.driver.session() as session:
            # Create Customers
            session.run("UNWIND $props AS map CREATE (c:Customer) SET c = map", 
                        {"props": list(customers_map.values())})
            # Create Devices
            session.run("UNWIND $props AS map CREATE (d:Device) SET d = map", 
                        {"props": list(devices_map.values())})
            # Create Receivers
            session.run("UNWIND $props AS map CREATE (r:Receiver) SET r = map", 
                        {"props": list(receivers_map.values())})
            
            # Create Ownership Relationship
            session.run("""
                UNWIND $props AS map 
                MATCH (c:Customer {id: map.customer_id})
                MATCH (d:Device {id: map.id})
                MERGE (c)-[:OWNS]->(d)
            """, {"props": list(devices_map.values())})

    # 5. Load Transactions in Batches
    print("Pushing Transactions to Supabase and Neo4j...")
    batch_size = 500
    for i in range(0, len(rows), batch_size):
        batch_rows = rows[i:i + batch_size]
        supabase_batch = []
        neo4j_batch = []
        
        for row in batch_rows:
            txn_id = row['id']
            timestamp = datetime.fromisoformat(row['timestamp'])
            
            # Prepare Supabase Object
            supabase_batch.append(DBTransaction(
                id=txn_id,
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
                timestamp=timestamp,
                is_fraud=row['is_fraud'] == 'True',
                fraud_type=row['fraud_type'] if row['fraud_type'] != '' else None,
                final_decision="BLOCK" if row['is_fraud'] == 'True' else "ALLOW",
                fusion_score=random.uniform(80, 100) if row['is_fraud'] == 'True' else random.uniform(0, 20)
            ))
            
            # Prepare Neo4j Data
            neo4j_batch.append({
                "id": txn_id,
                "customer_id": row['customer_id'],
                "device_id": row['device_id'],
                "receiver_id": row['receiver_id'],
                "amount": float(row['amount']),
                "timestamp": row['timestamp']
            })
        
        # Push to Supabase
        db.bulk_save_objects(supabase_batch)
        db.commit()
        
        # Push to Neo4j
        if neo4j_client.driver:
            with neo4j_client.driver.session() as session:
                session.run("""
                    UNWIND $props AS map
                    MATCH (c:Customer {id: map.customer_id})
                    MATCH (d:Device {id: map.device_id})
                    MATCH (r:Receiver {id: map.receiver_id})
                    CREATE (c)-[p:PERFORMED {id: map.id, amount: map.amount, timestamp: map.timestamp}]->(d)
                    CREATE (d)-[s:SENT_TO {id: map.id, amount: map.amount, timestamp: map.timestamp}]->(r)
                """, {"props": neo4j_batch})
        
        print(f"✅ Processed {i + len(batch_rows)} / {len(rows)} transactions...")

    # 6. Seed Agent Weights
    print("Seeding Agent Weights...")
    agents = [
        ("transaction_agent", 0.3),
        ("velocity_agent", 0.15),
        ("behavior_agent", 0.2),
        ("scam_agent", 0.15),
        ("graph_agent", 0.1),
        ("ato_agent", 0.1)
    ]
    for name, weight in agents:
        db.add(AgentWeight(
            agent_name=name,
            weight=weight,
            accuracy_last_30d=0.95,
            false_positive_rate=0.02
        ))
    db.commit()

    # 7. Seed Redis with sample velocity for the last 50 customers
    if redis_client:
        print("Seeding Redis velocity caches...")
        for row in rows[-50:]:
            cid = row['customer_id']
            # velocity:{customer_id}:1hr
            redis_client.incrby(f"velocity:{cid}:1hr", 1)
            redis_client.expire(f"velocity:{cid}:1hr", 3600)

    print("✨ Cloud seeding completed successfully!")
    db.close()

if __name__ == "__main__":
    seed_cloud()
