from typing import Dict, Any
from agents.base_agent import BaseAgent
from datetime import datetime, timedelta

class ATOAgent(BaseAgent):
    def __init__(self):
        super().__init__("ato_agent")

    async def analyze(self, transaction: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        - device_id not in customer's known devices → +40
        - location != home_location → +20
        - hour between 1-5 AM → +20
        - sim_last_changed within 48hrs → +30
        - failed_logins_7d > 3 → +20
        - Capped at 100
        """
        customer = context.get('customer', {})
        device = context.get('device', {})
        
        score = 0
        reasons = []

        # 1. Device Check
        if not device or not device.get('is_trusted', False):
            score += 40
            reasons.append("New or untrusted device fingerprint")

        # 2. Location Check
        home_loc = customer.get('home_location', '')
        curr_loc = transaction.get('location', '') # Assuming we have a string representation or similar
        # Simple string match for hackathon, but could be lat/long proximity
        if home_loc and curr_loc and home_loc.lower() not in curr_loc.lower():
            score += 20
            reasons.append(f"Transaction location ({curr_loc}) differs from home ({home_loc})")

        # 3. Time Check (1-5 AM)
        current_hour = transaction.get('timestamp').hour if hasattr(transaction.get('timestamp'), 'hour') else 0
        if 1 <= current_hour <= 5:
            score += 20
            reasons.append("Transaction during high-risk hours (1-5 AM)")

        # 4. SIM Change Check
        sim_last_changed = customer.get('sim_last_changed')
        if sim_last_changed and isinstance(sim_last_changed, datetime):
            if datetime.utcnow() - sim_last_changed < timedelta(hours=48):
                score += 30
                reasons.append("Recent SIM card change (within 48hrs)")

        # 5. Failed Logins Check
        failed_logins = customer.get('failed_logins_7d', 0)
        if failed_logins > 3:
            score += 20
            reasons.append(f"High failed login attempts: {failed_logins} in 7 days")

        return {
            "score": min(score, 100),
            "reasons": reasons,
            "agent": self.name
        }
