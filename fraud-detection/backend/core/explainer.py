from typing import List, Dict, Any

class Explainer:
    @staticmethod
    def explain(decision: str, fusion_score: float, agent_results: List[Dict[str, Any]]) -> str:
        """
        Returns a plain English reason string based on agents triggered and their scores.
        """
        if decision == "ALLOW" and fusion_score < 10:
            return "Transaction looks normal and matches your usual behavior."
        
        reasons = []
        for res in agent_results:
            if res['score'] > 40:
                reasons.extend(res['reasons'])
        
        if not reasons:
            return f"{decision}: Analysis shows unusual patterns with a risk score of {fusion_score:.1f}."
        
        explanation = f"{decision}: " + ". ".join(reasons[:3]) + "."
        return explanation

explainer = Explainer()
