from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import time
import uuid
from datetime import datetime

from db.supabase_client import get_db
from db.redis_client import get_redis
from models.db_models import DBTransaction, Customer, Device, Receiver, VelocityLog, User
from models.transaction import TransactionCreate, OTPVerify, AnalystVerdict
from agents import TransactionAgent, VelocityAgent, BehaviorAgent, ScamAgent, GraphAgent, ATOAgent
from core.router import router
from core.fusion import fusion
from core.decision import decision
from core.explainer import explainer

api_router = APIRouter()

# Initialize agents
agents_map = {
    "transaction_agent": TransactionAgent(),
    "velocity_agent": VelocityAgent(),
    "behavior_agent": BehaviorAgent(),
    "scam_agent": ScamAgent(),
    "graph_agent": GraphAgent(),
    "ato_agent": ATOAgent()
}

@api_router.post("/transaction")
async def process_transaction(txn: TransactionCreate, db: Session = Depends(get_db)):
    start_time = time.time()
    
    # 1. Fetch Context
    customer = db.query(Customer).filter(Customer.id == str(txn.customer_id)).first()
    if not customer:
        customer_dict = {
            "id": str(txn.customer_id),
            "avg_txn_amount": 500,
            "std_dev_amount": 100,
            "usual_hours": [9, 10, 11, 12, 13, 14, 15, 16, 17, 18],
            "home_location": "Mumbai",
            "usual_merchant_categories": ["Food", "Grocery", "Electronics"]
        }
    else:
        # Fixed the dict conversion to avoid sqlalchemy object issues
        customer_dict = {c.name: getattr(customer, c.name) for c in customer.__table__.columns}

    device = db.query(Device).filter(Device.id == str(txn.device_id)).first()
    device_dict = {c.name: getattr(device, c.name) for c in device.__table__.columns} if device else {}

    receiver = db.query(Receiver).filter(Receiver.id == str(txn.receiver_id)).first()
    receiver_dict = {c.name: getattr(receiver, c.name) for c in receiver.__table__.columns} if receiver else {}

    # Real-time Velocity from Redis
    r = get_redis()
    v_1hr_count = 0
    v_1hr_amount = 0.0
    if r:
        v_1hr_count = int(r.get(f"velocity:{txn.customer_id}:1hr") or 0)
        v_1hr_amount = float(r.get(f"velocity:{txn.customer_id}:1hr_amt") or 0.0)

    velocity = db.query(VelocityLog).filter(VelocityLog.customer_id == str(txn.customer_id)).first()
    velocity_dict = {c.name: getattr(velocity, c.name) for c in velocity.__table__.columns} if velocity else {}
    # Override with real-time Redis data for short window
    velocity_dict['window_1hr_count'] = v_1hr_count
    velocity_dict['window_1hr_amount'] = v_1hr_amount

    context = {
        "customer": customer_dict,
        "device": device_dict,
        "receiver": receiver_dict,
        "velocity": velocity_dict,
        "history": [] 
    }

    # 2. Routing
    txn_dict = txn.dict()
    triggered_agent_names, flags = router.route(txn_dict, context)

    # 3. Execution (Parallel)
    import asyncio
    tasks = []
    agent_names_list = []
    for name in triggered_agent_names:
        agent = agents_map.get(name)
        if agent:
            tasks.append(agent.analyze(txn_dict, context))
            agent_names_list.append(name)
    
    agent_results = await asyncio.gather(*tasks) if tasks else []

    # 4. Fusion
    weights = {name: 1.0 for name in triggered_agent_names}
    fusion_score = fusion.fuse(agent_results, weights)

    # 5. Decision
    final_decision = decision.decide(fusion_score)

    # 6. Explanation
    reason = explainer.explain(final_decision, fusion_score, agent_results)

    # 6a. Update Velocity in Redis if ALLOWED or OTP (tentative)
    if r and final_decision in ["ALLOW", "OTP"]:
        r.incrby(f"velocity:{txn.customer_id}:1hr", 1)
        r.expire(f"velocity:{txn.customer_id}:1hr", 3600)
        r.incrbyfloat(f"velocity:{txn.customer_id}:1hr_amt", txn.amount)
        r.expire(f"velocity:{txn.customer_id}:1hr_amt", 3600)

    # 6b. Determine Fraud Type based on highest scoring agent
    fraud_type = None
    if final_decision in ["BLOCK", "FLAG", "OTP"]:
        top_agent = max(agent_results, key=lambda x: x['score']) if agent_results else None
        if top_agent and top_agent['score'] > 30:
            agent_to_type = {
                "velocity_agent": "VELOCITY_ATTACK",
                "behavior_agent": "BEHAVIORAL_ANOMALY",
                "scam_agent": "SOCIAL_ENGINEERING",
                "graph_agent": "MULE_NETWORK",
                "ato_agent": "ACCOUNT_TAKEOVER",
                "transaction_agent": "RULE_VIOLATION"
            }
            fraud_type = agent_to_type.get(top_agent['agent'])

    processing_time = int((time.time() - start_time) * 1000)

    # 7. Persist
    db_txn = DBTransaction(
        id=str(uuid.uuid4()),
        customer_id=str(txn.customer_id),
        device_id=str(txn.device_id),
        receiver_id=str(txn.receiver_id),
        amount=txn.amount,
        transaction_type=txn.transaction_type,
        merchant_name=txn.merchant_name,
        merchant_category=txn.merchant_category,
        channel=txn.channel,
        transaction_notes=txn.transaction_notes,
        latitude=txn.latitude,
        longitude=txn.longitude,
        timestamp=txn.timestamp,
        fusion_score=fusion_score,
        final_decision=final_decision,
        decision_reason=reason,
        agents_triggered=triggered_agent_names,
        processing_time_ms=processing_time,
        is_fraud=(final_decision in ["BLOCK", "FLAG"]),
        fraud_type=fraud_type,
        # Specific scores
        velocity_score=next((r['score'] for r in agent_results if r['agent'] == 'velocity_agent'), 0),
        behavior_score=next((r['score'] for r in agent_results if r['agent'] == 'behavior_agent'), 0),
        scam_score=next((r['score'] for r in agent_results if r['agent'] == 'scam_agent'), 0),
        graph_score=next((r['score'] for r in agent_results if r['agent'] == 'graph_agent'), 0),
        ato_score=next((r['score'] for r in agent_results if r['agent'] == 'ato_agent'), 0),
    )
    
    db.add(db_txn)
    db.commit()
    db.refresh(db_txn)

    return {
        "decision": final_decision,
        "risk_score": fusion_score,
        "reason": reason,
        "transaction_id": db_txn.id,
        "agents_triggered": triggered_agent_names,
        "fraud_type": fraud_type
    }

@api_router.post("/verify-otp")
async def verify_otp(data: OTPVerify, db: Session = Depends(get_db)):
    txn = db.query(DBTransaction).filter(DBTransaction.id == data.transaction_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    if data.otp == "123456":
        txn.otp_verified = True
        txn.final_decision = "ALLOW"
        txn.decision_reason = "OTP Verified by User"
        txn.is_fraud = False
        db.commit()
        return {"status": "success", "message": "OTP verified successfully"}
    else:
        return {"status": "failed", "message": "Invalid OTP"}

@api_router.post("/transactions/verdict")
async def submit_verdict(data: AnalystVerdict, db: Session = Depends(get_db)):
    txn = db.query(DBTransaction).filter(DBTransaction.id == data.transaction_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    txn.analyst_reviewed = True
    if data.verdict == "CONFIRM_FRAUD":
        txn.is_fraud = True
        txn.final_decision = "BLOCK"
    elif data.verdict == "FALSE_POSITIVE":
        txn.is_fraud = False
        txn.final_decision = "ALLOW"
    
    if data.notes:
        txn.decision_reason += f" | Analyst Notes: {data.notes}"
        
    db.commit()
    return {"status": "success", "message": "Verdict submitted successfully"}

@api_router.get("/transactions")
async def get_transactions(db: Session = Depends(get_db)):
    print("DEBUG: GET /api/transactions called")
    txns = db.query(DBTransaction).order_by(DBTransaction.created_at.desc()).limit(100).all()
    print(f"DEBUG: Returning {len(txns)} transactions")
    return txns

@api_router.get("/transactions/customer/{customer_id}")
async def get_customer_transactions(customer_id: str, db: Session = Depends(get_db)):
    return db.query(DBTransaction).filter(DBTransaction.customer_id == customer_id).order_by(DBTransaction.created_at.desc()).all()
