from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional
from uuid import UUID

class CustomerBase(BaseModel):
    name: str
    phone: str
    account_age_days: int
    kyc_tier: int = Field(..., ge=1, le=3)
    trust_score: float = 0.0
    avg_monthly_spend: float = 0.0
    avg_txn_amount: float = 0.0
    std_dev_amount: float = 0.0
    usual_hours: List[int] = []
    usual_merchant_categories: List[str] = []
    usual_receivers: List[str] = []
    home_location: str
    sim_last_changed: Optional[datetime] = None
    failed_logins_7d: int = 0
    is_flagged: bool = False

class DeviceBase(BaseModel):
    device_fingerprint: str
    customer_id: UUID
    device_model: str
    is_rooted: bool = False
    first_seen: datetime = Field(default_factory=datetime.now)
    last_seen: datetime = Field(default_factory=datetime.now)
    accounts_on_device: int = 1
    is_trusted: bool = True
    ip_address: str
    is_vpn: bool = False

class ReceiverBase(BaseModel):
    upi_id: str
    name: str
    account_age_days: int
    incoming_txn_count_7d: int = 0
    unique_senders_7d: int = 0
    total_received_7d: float = 0.0
    outgoing_within_1hr: bool = False
    is_known_mule: bool = False
    risk_score: float = 0.0
    first_seen: datetime = Field(default_factory=datetime.now)

class TransactionBase(BaseModel):
    customer_id: UUID
    device_id: UUID
    receiver_id: UUID
    amount: float
    transaction_type: str
    merchant_name: str
    merchant_category: str
    channel: str
    transaction_notes: Optional[str] = None
    latitude: float
    longitude: float
    timestamp: datetime = Field(default_factory=datetime.now)

class TransactionCreate(TransactionBase):
    pass

class OTPVerify(BaseModel):
    transaction_id: str
    otp: str

class AnalystVerdict(BaseModel):
    transaction_id: str
    verdict: str # 'CONFIRM_FRAUD' or 'FALSE_POSITIVE'
    notes: Optional[str] = None

class TransactionResponse(TransactionBase):
    id: UUID
    confidence_score: float = 0.0
    routing_reason: List[str] = []
    velocity_score: float = 0.0
    behavior_score: float = 0.0
    scam_score: float = 0.0
    graph_score: float = 0.0
    ato_score: float = 0.0
    cumulative_risk_score: float = 0.0
    fusion_score: float = 0.0
    final_decision: str
    decision_reason: str
    agents_triggered: List[str] = []
    processing_time_ms: int
    is_fraud: bool = False
    fraud_type: Optional[str] = None
    created_at: datetime
