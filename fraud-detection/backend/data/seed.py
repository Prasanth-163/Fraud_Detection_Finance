import sys
import os
import uuid
from datetime import datetime, timedelta
import random

# Add backend to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db.supabase_client import SessionLocal, engine, Base
from models.db_models import Customer, Device, Receiver, AgentWeight, User, VelocityLog
import auth

def seed_data():
    db = SessionLocal()
    
    # Create tables
    Base.metadata.create_all(bind=engine)

    # 1. Seed Agent Weights
    agents = [
        ("transaction_agent", 0.3),
        ("velocity_agent", 0.15),
        ("behavior_agent", 0.2),
        ("scam_agent", 0.15),
        ("graph_agent", 0.1),
        ("ato_agent", 0.1)
    ]
    for name, weight in agents:
        if not db.query(AgentWeight).filter(AgentWeight.agent_name == name).first():
            db.add(AgentWeight(
                agent_name=name,
                weight=weight,
                accuracy_last_30d=0.95,
                false_positive_rate=0.02
            ))

    # 2. Seed Customers
    indian_names = [
        "Aarav Sharma", "Vivaan Gupta", "Aditya Patel", "Vihaan Singh", "Arjun Reddy",
        "Sai Kumar", "Ishaan Iyer", "Aravind Nair", "Rahul Verma", "Ananya Rao",
        "Diya Mishra", "Priya Das", "Saanvi Joshi", "Myra Kulkarni", "Anika Choudhury"
    ]
    
    cities = ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Pune", "Kolkata"]
    
    customers = []
    for i, name in enumerate(indian_names):
        customer_id = str(uuid.uuid4())
        c = Customer(
            id=customer_id,
            name=name,
            phone=f"+91 98765 4321{i:1d}",
            account_age_days=random.randint(100, 2000),
            kyc_tier=random.randint(1, 3),
            trust_score=random.uniform(0.7, 0.99),
            avg_monthly_spend=random.uniform(10000, 50000),
            avg_txn_amount=random.uniform(500, 5000),
            std_dev_amount=random.uniform(100, 1000),
            usual_hours=[9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21],
            usual_merchant_categories=["Grocery", "Food", "Travel", "Electronics"],
            home_location=random.choice(cities),
            sim_last_changed=datetime.utcnow() - timedelta(days=random.randint(30, 365)),
            failed_logins_7d=0,
            is_flagged=False
        )
        db.add(c)
        customers.append(c)
        
        # Seed Velocity for each customer
        v = VelocityLog(
            id=str(uuid.uuid4()),
            customer_id=customer_id,
            window_1hr_count=0,
            window_1hr_amount=0.0,
            window_24hr_count=1,
            window_24hr_amount=1200.0,
            window_30d_amount=15000.0
        )
        db.add(v)

    # 3. Seed Devices
    for c in customers:
        d = Device(
            id=str(uuid.uuid4()),
            device_fingerprint=f"fg_{c.name.replace(' ', '_').lower()}_{random.randint(1000, 9999)}",
            customer_id=c.id,
            device_model="Samsung Galaxy S23" if random.random() > 0.5 else "iPhone 14",
            is_rooted=False,
            accounts_on_device=1,
            is_trusted=True,
            ip_address=f"192.168.1.{random.randint(1, 254)}",
            is_vpn=False
        )
        db.add(d)

    # 4. Seed Receivers (Mule/Normal)
    receivers = [
        ("Rahul Mule", "rahul.mule@okicici", True),
        ("Zomato", "zomato@paytm", False),
        ("Amazon Pay", "amazon@aws", False),
        ("Unknown Scammer", "win.prize@upi", True),
        ("Local Kirana", "kirana.store@ybl", False)
    ]
    for name, upi, is_mule in receivers:
        r = Receiver(
            id=str(uuid.uuid4()),
            upi_id=upi,
            name=name,
            account_age_days=random.randint(10, 500),
            is_known_mule=is_mule,
            risk_score=0.9 if is_mule else 0.1,
            unique_senders_7d=random.randint(50, 200) if is_mule else random.randint(1, 5)
        )
        db.add(r)

    # 5. Seed Users
    # Admin User
    admin_user = User(
        id=str(uuid.uuid4()),
        username="admin",
        hashed_password=auth.get_password_hash("admin123"),
        role="admin"
    )
    db.add(admin_user)

    # Customer User (linked to Aarav Sharma)
    if customers:
        aarav = customers[0]
        customer_user = User(
            id=str(uuid.uuid4()),
            username="aarav",
            hashed_password=auth.get_password_hash("aarav123"),
            role="user",
            customer_id=aarav.id
        )
        db.add(customer_user)

    db.commit()
    print("Seeding completed successfully!")
    db.close()

if __name__ == "__main__":
    seed_data()
