from typing import Dict, Any

class Decision:
    @staticmethod
    def decide(fusion_score: float) -> str:
        """
        - fusion_score 0-30 → ALLOW
        - fusion_score 30-60 → OTP
        - fusion_score 60-80 → FLAG
        - fusion_score 80+ → BLOCK
        """
        if fusion_score < 30:
            return "ALLOW"
        elif fusion_score < 60:
            return "OTP"
        elif fusion_score < 80:
            return "FLAG"
        else:
            return "BLOCK"

decision = Decision()
