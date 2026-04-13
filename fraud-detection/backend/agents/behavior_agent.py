from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from datetime import datetime

class BehaviorAgent(BaseAgent):
    def __init__(self):
        super().__init__("behavior_agent")

    async def analyze(self, transaction: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Behavioral Analysis:
        - Z-score on amount: z = (amount - avg) / std_dev
        - Hour anomaly and merchant category anomaly
        - Trust signals: Lower score if matches behavior
        """
        customer = context.get('customer', {})
        
        amount = transaction.get('amount', 0)
        avg = customer.get('avg_txn_amount', 500) # Default to 500 if unknown
        std_dev = customer.get('std_dev_amount', 100) # Default to 100 if unknown
        
        score = 0
        reasons = []

        # 1. Z-score Analysis (Focus on high-spending anomalies)
        if std_dev > 0:
            if amount > avg:
                z = (amount - avg) / std_dev
                if z > 5:
                    score += 85
                    reasons.append(f"Extreme outlier: Amount is {z:.1f}x outside your usual spending")
                elif z > 3:
                    score += 60
                    reasons.append(f"High deviation: Amount is {z:.1f}x outside your usual range")
                elif z > 2:
                    score += 35
                    reasons.append(f"Unusual amount: {z:.1f}x deviation from historical average")
            else:
                # Trust Signal: Transaction is within or below your usual spending volume
                score -= 15
        else:
            # Cold Start / No History Logic:
            # Provide a 'Grace Baseline' of ₹3000 for new users
            if amount > 3000:
                score += 75
                reasons.append(f"High-value transaction (₹{amount}) for a new account with no history")
            else:
                # Trust Signal: Small initial transactions are building trust
                score -= 20

        # 2. Hour Anomaly
        ts = transaction.get('timestamp')
        if isinstance(ts, str):
            try:
                ts = datetime.fromisoformat(ts.replace('Z', '+00:00'))
            except:
                ts = datetime.now()
        
        current_hour = ts.hour if ts else 0
        usual_hours = customer.get('usual_hours', [])
        
        if usual_hours:
            if current_hour in usual_hours:
                # Trust Signal: Matches usual activity window
                score -= 10
            else:
                score += 25
                reasons.append(f"Transaction at unusual hour ({current_hour}:00)")

        # 3. Merchant Category Anomaly
        usual_cats = customer.get('usual_merchant_categories', [])
        current_cat = transaction.get('merchant_category', '')
        
        if usual_cats and current_cat:
            if current_cat in usual_cats:
                # Trust Signal: Familiar merchant type
                score -= 10
            else:
                score += 20
                reasons.append(f"New merchant category: {current_cat}")

        # Final Score Normalization
        # If it matches behavior, the score will be very low (even negative, which is clamped to 0)
        final_score = max(0, score)
        if final_score < 15:
            reasons = ["Matches your historical behavioral profile."]
        
        return {
            "score": min(final_score, 100),
            "reasons": reasons,
            "agent": self.name
        }
