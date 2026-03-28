from typing import List, Dict, Any

class Fusion:
    @staticmethod
    def fuse(agent_results: List[Dict[str, Any]], weights: Dict[str, float]) -> float:
        """
        Weighted average of all triggered agent scores.
        Handles conflicts (differences > 40 points).
        """
        if not agent_results:
            return 0.0

        # Extract scores
        scores = {res['agent']: res['score'] for res in agent_results}
        
        # Conflict detection
        triggered_agents = scores.keys()
        final_scores = scores.copy()
        
        # Basic weighted average logic
        total_weight = 0.0
        weighted_sum = 0.0
        
        for agent, score in final_scores.items():
            weight = weights.get(agent, 1.0)
            
            # Simple conflict logic for hackathon
            # If two agents differ by > 40 points, we prioritize the higher risk signal
            for other_agent, other_score in final_scores.items():
                if agent != other_agent and abs(score - other_score) > 40:
                    # Boost weight of higher score (risk signals are prioritized)
                    if score > other_score:
                        weight *= 1.5
                    else:
                        weight *= 0.5
            
            weighted_sum += score * weight
            total_weight += weight

        return weighted_sum / total_weight if total_weight > 0 else 0.0

fusion = Fusion()
