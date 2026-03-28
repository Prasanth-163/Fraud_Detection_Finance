from typing import Dict, Any
from agents.base_agent import BaseAgent

class TransactionAgent(BaseAgent):
    def __init__(self):
        super().__init__("transaction_agent")

    async def analyze(self, transaction: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Computes 6 weighted checks:
        - amount deviation from avg_txn_amount (weight 0.30)
        - merchant_category risk level (weight 0.25)
        - hour vs usual_hours (weight 0.15)
        - device known or new (weight 0.15)
        - receiver known or new (weight 0.10)
        - velocity last 1hr (weight 0.05)
        """
        customer = context.get('customer', {})
        device = context.get('device', {})
        receiver = context.get('receiver', {})
        velocity = context.get('velocity', {})

        score = 0
        reasons = []

        # 1. Amount deviation (Weight 0.30)
        avg_amt = customer.get('avg_txn_amount', 0)
        std_dev = customer.get('std_dev_amount', 0)
        amount = transaction.get('amount', 0)
        
        if avg_amt > 0:
            deviation = abs(amount - avg_amt)
            if std_dev > 0:
                z_score = deviation / std_dev
                if z_score > 3:
                    score += 30
                    reasons.append("Extreme amount deviation")
                elif z_score > 2:
                    score += 15
                    reasons.append("High amount deviation")
            else:
                if amount > avg_amt * 5:
                    score += 30
                    reasons.append("Amount 5x higher than average")
                elif amount > avg_amt * 2:
                    score += 15
                    reasons.append("Amount 2x higher than average")

        # 2. Merchant category risk (Weight 0.25)
        # Assuming we have a risk mapping or it's not in usual_merchant_categories
        usual_cats = customer.get('usual_merchant_categories', [])
        current_cat = transaction.get('merchant_category', '')
        if usual_cats and current_cat not in usual_cats:
            score += 25
            reasons.append(f"Unusual merchant category: {current_cat}")

        # 3. Hour vs usual_hours (Weight 0.15)
        usual_hours = customer.get('usual_hours', [])
        current_hour = transaction.get('timestamp').hour if hasattr(transaction.get('timestamp'), 'hour') else 0
        if usual_hours and current_hour not in usual_hours:
            score += 15
            reasons.append(f"Unusual transaction hour: {current_hour}")

        # 4. Device known or new (Weight 0.15)
        if not device or not device.get('is_trusted', False):
            score += 15
            reasons.append("Untrusted or new device")

        # 5. Receiver known or new (Weight 0.10)
        usual_receivers = customer.get('usual_receivers', [])
        current_receiver = transaction.get('receiver_id', '')
        if usual_receivers and str(current_receiver) not in usual_receivers:
            score += 10
            reasons.append("New or unusual receiver")

        # 6. Velocity last 1hr (Weight 0.05)
        v_1hr = velocity.get('window_1hr_count', 0)
        if v_1hr > 5:
            score += 5
            reasons.append("High 1-hour transaction velocity")

        return {
            "score": min(score, 100),
            "reasons": reasons,
            "agent": self.name
        }
