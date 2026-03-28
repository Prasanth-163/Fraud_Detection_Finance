import sys
import os
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from db.supabase_client import engine
from models.db_models import Customer, Device, Receiver

SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

def get_ids():
    customer = db.query(Customer).first()
    device = db.query(Device).filter(Device.customer_id == customer.id).first()
    receiver = db.query(Receiver).filter(Receiver.is_known_mule == False).first()
    mule = db.query(Receiver).filter(Receiver.is_known_mule == True).first()
    
    print(f"CUSTOMER_ID={customer.id}")
    print(f"DEVICE_ID={device.id}")
    print(f"RECEIVER_ID={receiver.id}")
    print(f"MULE_ID={mule.id if mule else 'None'}")

if __name__ == "__main__":
    get_ids()
