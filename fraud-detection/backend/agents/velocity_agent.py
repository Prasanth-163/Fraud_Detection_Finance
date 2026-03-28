from typing import Dict, Any
from agents.base_agent import BaseAgent

class VelocityAgent(BaseAgent):
    def __init__(self):
        super().__init__("velocity_agent")

    async def analyze(self, transaction: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reads velocity stats and assigns scores:
        - Score 0 if txns < 3/hr
        - Score 40 if txns 3-5/hr
        - Score 70 if txns 5-10/hr  
        - Score 90 if txns > 10/hr
        Also checks amount totals.
        """
        velocity = context.get('velocity', {})
        v_1hr_count = velocity.get('window_1hr_count', 0)
        v_1hr_amount = velocity.get('window_1hr_amount', 0)
        v_24hr_count = velocity.get('window_24hr_count', 0)
        v_24hr_amount = velocity.get('window_24hr_amount', 0)

        score = 0
        reasons = []

        if v_1hr_count > 10:
            score = 90
            reasons.append(f"Extreme high velocity: {v_1hr_count} txns/hr")
        elif v_1hr_count >= 5:
            score = 70
            reasons.append(f"High velocity: {v_1hr_count} txns/hr")
        elif v_1hr_count >= 3:
            score = 40
            reasons.append(f"Elevated velocity: {v_1hr_count} txns/hr")
        
        # Additional check on amount
        customer = context.get('customer', {})
        avg_monthly = customer.get('avg_monthly_spend', 0)
        if avg_monthly > 0 and v_1hr_amount > (avg_monthly / 10):
            score = max(score, 60)
            reasons.append("High amount spent in 1-hour window")

        return {
            "score": min(score, 100),
            "reasons": reasons,
            "agent": self.name
        }
