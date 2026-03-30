from typing import Dict, Any, List
from agents.base_agent import BaseAgent

class BehaviorAgent(BaseAgent):
    def __init__(self):
        super().__init__("behavior_agent")

    async def analyze(self, transaction: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        - Z-score on amount: z = (amount - avg) / std_dev
        - Also checks hour anomaly and merchant category anomaly
        """
        customer = context.get('customer', {})
        history: List[Dict] = context.get('history', [])
        
        amount = transaction.get('amount', 0)
        avg = customer.get('avg_txn_amount', 0)
        std_dev = customer.get('std_dev_amount', 0)
        
        score = 0
        reasons = []

        # Cold Start: New account scrutiny
        if not avg or customer.get('account_age_days', 0) < 1:
            score += 45
            reasons.append("New account cold-start scrutiny:establishing behavioral baseline")

        # Z-score Analysis
        if std_dev > 0:
            z = abs(amount - avg) / std_dev
            if z > 3:
                score += 60
                reasons.append(f"Transaction amount is {z:.1f} std deviations from mean")
            elif z > 2:
                score += 30
                reasons.append(f"Transaction amount is {z:.1f} std deviations from mean")
            else:
                score += 10
        else:
            # Fallback if no std_dev
            if avg > 0 and amount > avg * 4:
                score += 40
                reasons.append("Significant amount increase over average")

        # Hour Anomaly
        usual_hours = customer.get('usual_hours', [])
        current_hour = transaction.get('timestamp').hour if hasattr(transaction.get('timestamp'), 'hour') else 0
        if usual_hours and current_hour not in usual_hours:
            score += 20
            reasons.append(f"Transaction at unusual hour ({current_hour}:00)")

        # Merchant Anomaly
        usual_cats = customer.get('usual_merchant_categories', [])
        current_cat = transaction.get('merchant_category', '')
        if usual_cats and current_cat not in usual_cats:
            score += 20
            reasons.append(f"Unusual merchant category: {current_cat}")

        return {
            "score": min(score, 100),
            "reasons": reasons,
            "agent": self.name
        }
