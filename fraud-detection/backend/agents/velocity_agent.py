from typing import Dict, Any
from agents.base_agent import BaseAgent

class VelocityAgent(BaseAgent):
    def __init__(self):
        super().__init__("velocity_agent")

    async def analyze(self, transaction: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Velocity Analysis:
        - Checks real-time counts/amounts against historical patterns.
        - Provides trust signals for normal behavior.
        """
        velocity = context.get('velocity', {})
        v_1hr_count = velocity.get('window_1hr_count', 0)
        v_1hr_amount = velocity.get('window_1hr_amount', 0)
        
        score = 0
        reasons = []

        # 1. Frequency Analysis (Relaxed for human behavior)
        if v_1hr_count >= 12:
            score += 95
            reasons.append(f"Critical velocity: {v_1hr_count} txns/hr (Bot/Script Pattern)")
        elif v_1hr_count >= 8:
            score += 65
            reasons.append(f"High velocity: {v_1hr_count} transactions/hr")
        elif v_1hr_count >= 5:
            score += 35
            reasons.append(f"Elevated velocity: {v_1hr_count} transactions/hr")
        elif v_1hr_count <= 2:
            # Trust Signal: Normal human frequency
            score -= 15

        # 2. Volume Analysis (With Baseline Protection)
        customer = context.get('customer', {})
        # Use a baseline of ₹10,000 if the user is new/has no history
        avg_monthly = max(customer.get('avg_monthly_spend', 0), 10000) 
        
        # Only flag as a spike if it exceeds 30% of monthly average in ONE hour
        if v_1hr_amount > (avg_monthly * 0.3):
            score += 50
            reasons.append(f"Significant spending spike: ₹{v_1hr_amount} in 1 hour")
        elif v_1hr_amount < (avg_monthly * 0.1):
            # Trust Signal: Spending is very low compared to capacity
            score -= 10

        final_score = max(0, score)
        if final_score < 10:
            reasons = ["Velocity patterns are within your normal trusted limits."]

        return {
            "score": min(final_score, 100),
            "reasons": reasons,
            "agent": self.name
        }
