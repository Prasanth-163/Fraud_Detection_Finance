from sqlalchemy import Column, String, Float, Boolean, DateTime, Integer, ForeignKey, JSON
from sqlalchemy.orm import relationship
from db.supabase_client import Base
from datetime import datetime
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=generate_uuid)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="user") # 'admin' or 'user'
    customer_id = Column(String, ForeignKey("customers.id"), nullable=True)
    is_active = Column(Boolean, default=True)

class Customer(Base):
    __tablename__ = "customers"
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String)
    phone = Column(String)
    account_age_days = Column(Integer)
    kyc_tier = Column(Integer)
    trust_score = Column(Float, default=0.0)
    avg_monthly_spend = Column(Float, default=0.0)
    avg_txn_amount = Column(Float, default=0.0)
    std_dev_amount = Column(Float, default=0.0)
    usual_hours = Column(JSON) # List[int]
    usual_merchant_categories = Column(JSON) # List[str]
    usual_receivers = Column(JSON) # List[str]
    home_location = Column(String)
    sim_last_changed = Column(DateTime)
    failed_logins_7d = Column(Integer, default=0)
    is_flagged = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Device(Base):
    __tablename__ = "devices"
    id = Column(String, primary_key=True, default=generate_uuid)
    device_fingerprint = Column(String, unique=True)
    customer_id = Column(String, ForeignKey("customers.id"))
    device_model = Column(String)
    is_rooted = Column(Boolean, default=False)
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    accounts_on_device = Column(Integer, default=1)
    is_trusted = Column(Boolean, default=True)
    ip_address = Column(String)
    is_vpn = Column(Boolean, default=False)

class Receiver(Base):
    __tablename__ = "receivers"
    id = Column(String, primary_key=True, default=generate_uuid)
    upi_id = Column(String, unique=True)
    name = Column(String)
    account_age_days = Column(Integer)
    incoming_txn_count_7d = Column(Integer, default=0)
    unique_senders_7d = Column(Integer, default=0)
    total_received_7d = Column(Float, default=0.0)
    outgoing_within_1hr = Column(Boolean, default=False)
    is_known_mule = Column(Boolean, default=False)
    risk_score = Column(Float, default=0.0)
    first_seen = Column(DateTime, default=datetime.utcnow)

class DBTransaction(Base):
    __tablename__ = "transactions"
    id = Column(String, primary_key=True, default=generate_uuid)
    customer_id = Column(String, ForeignKey("customers.id"))
    device_id = Column(String, ForeignKey("devices.id"))
    receiver_id = Column(String, ForeignKey("receivers.id"))
    amount = Column(Float)
    transaction_type = Column(String)
    merchant_name = Column(String)
    merchant_category = Column(String)
    channel = Column(String)
    transaction_notes = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Analysis results
    confidence_score = Column(Float, default=0.0)
    routing_reason = Column(JSON)
    velocity_score = Column(Float, default=0.0)
    behavior_score = Column(Float, default=0.0)
    scam_score = Column(Float, default=0.0)
    graph_score = Column(Float, default=0.0)
    ato_score = Column(Float, default=0.0)
    cumulative_risk_score = Column(Float, default=0.0)
    fusion_score = Column(Float, default=0.0)
    final_decision = Column(String)
    decision_reason = Column(String)
    agents_triggered = Column(JSON)
    processing_time_ms = Column(Integer)
    is_fraud = Column(Boolean, default=False)
    fraud_type = Column(String)
    otp_verified = Column(Boolean, default=False)
    analyst_reviewed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class VelocityLog(Base):
    __tablename__ = "velocity_logs"
    id = Column(String, primary_key=True, default=generate_uuid)
    customer_id = Column(String, ForeignKey("customers.id"))
    window_1hr_count = Column(Integer, default=0)
    window_1hr_amount = Column(Float, default=0.0)
    window_24hr_count = Column(Integer, default=0)
    window_24hr_amount = Column(Float, default=0.0)
    window_30d_amount = Column(Float, default=0.0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class FraudCase(Base):
    __tablename__ = "fraud_cases"
    id = Column(String, primary_key=True, default=generate_uuid)
    transaction_id = Column(String, ForeignKey("transactions.id"))
    customer_id = Column(String, ForeignKey("customers.id"))
    fraud_type = Column(String)
    agents_that_flagged = Column(JSON)
    analyst_verdict = Column(String)
    resolution_notes = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)

class AgentWeight(Base):
    __tablename__ = "agent_weights"
    agent_name = Column(String, primary_key=True)
    weight = Column(Float)
    accuracy_last_30d = Column(Float)
    false_positive_rate = Column(Float)
    last_updated = Column(DateTime, default=datetime.utcnow)
