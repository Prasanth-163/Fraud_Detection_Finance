import sys
import os
import uuid
import random
from datetime import datetime, timedelta
from sqlalchemy.orm import sessionmaker

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from db.supabase_client import engine
from models.db_models import DBTransaction, Customer, Device, Receiver

SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

def seed_history():
    print("Seeding transaction history for Admin Dashboard...")
    
    customer = db.query(Customer).first()
    device = db.query(Device).filter(Device.customer_id == customer.id).first()
    receivers = db.query(Receiver).all()
    
    if not customer or not receivers:
        print("Error: Run seed.py first to create customers and receivers!")
        return

    scenarios = [
        {"merchant": "Amazon India", "amount": 1200, "decision": "ALLOW", "reason": "Normal shopping pattern within limits.", "score": 12},
        {"merchant": "Zomato", "amount": 450, "decision": "ALLOW", "reason": "Frequent merchant, low risk.", "score": 5},
        {"merchant": "CryptoExchange", "amount": 85000, "decision": "BLOCK", "reason": "High-value transfer to unknown high-risk receiver.", "score": 92, "type": "MULE_NETWORK"},
        {"merchant": "Local Kirana", "amount": 200, "decision": "ALLOW", "reason": "Proximity match, trusted device.", "score": 2},
        {"merchant": "Unknown VPA", "amount": 5000, "decision": "OTP", "reason": "New receiver with suspicious account age.", "score": 45},
        {"merchant": "Prize Winner LLC", "amount": 10000, "decision": "BLOCK", "reason": "LLM Scam Agent detected high-urgency social engineering patterns.", "score": 88, "type": "SCAM"},
        {"merchant": "Apple Store", "amount": 145000, "decision": "FLAG", "reason": "Significant deviation from average spend.", "score": 65, "type": "BEHAVIOR_ANOMALY"},
        {"merchant": "Transfer to Rahul", "amount": 2000, "decision": "ALLOW", "reason": "Recurring transfer.", "score": 15},
        {"merchant": "International Travel", "amount": 12000, "decision": "OTP", "reason": "Location shift detected (Mumbai -> Dubai).", "score": 55, "type": "ATO_ATTEMPT"},
        {"merchant": "Netflix", "amount": 499, "decision": "ALLOW", "reason": "Subscription match.", "score": 1},
    ]

    for i, s in enumerate(scenarios):
        txn = DBTransaction(
            id=str(uuid.uuid4()),
            customer_id=customer.id,
            device_id=device.id,
            receiver_id=random.choice(receivers).id,
            amount=s["amount"],
            transaction_type="UPI_PAYMENT",
            merchant_name=s["merchant"],
            merchant_category="Shopping" if s["amount"] > 1000 else "Food",
            channel="MOBILE_APP",
            final_decision=s["decision"],
            decision_reason=s["reason"],
            fusion_score=s["score"],
            is_fraud=True if s["decision"] == "BLOCK" else False,
            fraud_type=s.get("type"),
            agents_triggered=["transaction_agent", "velocity_agent", "scam_agent"],
            processing_time_ms=random.randint(120, 450),
            timestamp=datetime.utcnow() - timedelta(minutes=random.randint(5, 500))
        )
        
        # Add random scores for agents to show in the modal
        txn.behavior_score = random.randint(0, 30) if s["decision"] == "ALLOW" else random.randint(60, 95)
        txn.velocity_score = random.randint(0, 20)
        txn.scam_score = 90 if s.get("type") == "SCAM" else 10
        txn.graph_score = 85 if s.get("type") == "MULE_NETWORK" else 5
        txn.ato_score = 75 if s.get("type") == "ATO_ATTEMPT" else 0
        
        db.add(txn)

    db.commit()
    print("Done! Admin Dashboard should now be populated.")

if __name__ == "__main__":
    seed_history()
