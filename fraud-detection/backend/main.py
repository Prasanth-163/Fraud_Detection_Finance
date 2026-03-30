from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import Optional, List
import uuid

from config import settings
from db.supabase_client import engine, Base, get_db
from models.db_models import User, Device, Receiver, Customer
from api.transactions import api_router
import auth

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For hackathon, allow all
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the main transaction API
app.include_router(api_router, prefix="/api")

@app.get("/")
async def root():
    return {
        "status": "ok",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "infrastructure": {
            "database": "connected",
            "redis": "configured" if settings.REDIS_URL else "local_fallback",
            "neo4j": "configured" if settings.NEO4J_URI else "local_fallback",
            "gemini": "configured" if settings.GEMINI_API_KEY else "local_fallback"
        }
    }

# --- Auth Endpoints ---

class UserCreate(auth.BaseModel): # Using BaseModel from pydantic for type hinting
    username: str
    password: str
    role: Optional[str] = "user"
    customer_id: Optional[str] = None

@app.post("/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # 1. Create a Customer record first
    customer_id = str(uuid.uuid4())
    new_customer = Customer(
        id=customer_id,
        name=user.username,
        phone="+91 00000 00000",
        account_age_days=0,
        kyc_tier=1,
        trust_score=0.5
    )
    db.add(new_customer)
    
    # 2. Create the User linked to this Customer
    hashed_pw = auth.get_password_hash(user.password)
    new_user = User(
        id=str(uuid.uuid4()), 
        username=user.username, 
        hashed_password=hashed_pw,
        role=user.role or "user",
        customer_id=customer_id
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"status": "success", "username": user.username, "role": new_user.role}

@app.post("/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username, "role": user.role, "customer_id": user.customer_id}, 
        expires_delta=access_token_expires
    )
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "role": user.role,
        "customer_id": user.customer_id
    }

@app.get("/api/customer-context/{customer_id}")
def get_customer_context(customer_id: str, db: Session = Depends(get_db)):
    # If the user is passing a username instead of UUID, find the customer_id
    actual_customer_id = customer_id
    db_user = db.query(User).filter(User.username == customer_id).first()
    if db_user and db_user.customer_id:
        actual_customer_id = db_user.customer_id

    # 1. Check for device, if none, create a default one for this new user
    device = db.query(Device).filter(Device.customer_id == actual_customer_id).first()
    if not device:
        device = Device(
            id=str(uuid.uuid4()),
            customer_id=actual_customer_id,
            device_fingerprint=f"gen_{actual_customer_id[:8]}",
            device_model="Generic Smartphone",
            is_trusted=True
        )
        db.add(device)
        db.commit()
        db.refresh(device)
    
    # 2. Get a standard receiver for them to pay to
    receiver = db.query(Receiver).filter(Receiver.is_known_mule == False).first()
    mule = db.query(Receiver).filter(Receiver.is_known_mule == True).first()
    
    return {
        "customer_id": actual_customer_id,
        "device_id": device.id,
        "receiver_id": receiver.id if receiver else None,
        "mule_id": mule.id if mule else None
    }
