from db.supabase_client import engine, Base
from models.db_models import User, Customer, Device, Receiver, DBTransaction, VelocityLog, FraudCase, AgentWeight

def recreate_db():
    print("Dropping all tables...")
    Base.metadata.drop_all(bind=engine)
    print("Creating all tables...")
    Base.metadata.create_all(bind=engine)
    print("Database recreated successfully.")

if __name__ == "__main__":
    recreate_db()
