from typing import List, Dict, Any

class Fusion:
    @staticmethod
    def fuse(agent_results: List[Dict[str, Any]], weights: Dict[str, float]) -> float:
        if not agent_results:
            return 0.0

        scores = [res['score'] for res in agent_results]
        max_score = max(scores)
        
        # Weighted Average calculation
        total_weight = 0.0
        weighted_sum = 0.0
        for res in agent_results:
            agent = res['agent']
            score = res['score']
            weight = weights.get(agent, 1.0)
            
            # Boost weight if the agent is highly confident in risk
            if score > 70:
                weight *= 2.0
            
            weighted_sum += score * weight
            total_weight += weight

        avg_score = weighted_sum / total_weight if total_weight > 0 else 0.0

        # Peak Risk Logic: If any agent is > 85% sure it's fraud, 
        # the final score should reflect that peak risk, not an average.
        if max_score > 85:
            return max_score * 0.9 + avg_score * 0.1
        
        return avg_score

fusion = Fusion()
