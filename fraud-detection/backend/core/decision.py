from typing import Dict, Any

class Decision:
    @staticmethod
    def decide(fusion_score: float) -> str:
        """
        Decision Matrix (Sharpened):
        - 0-35   → ALLOW
        - 35-65  → OTP
        - 65-85  → FLAG
        - 85-100 → BLOCK
        """
        if fusion_score < 35:
            return "ALLOW"
        elif fusion_score < 65:
            return "OTP"
        elif fusion_score < 85:
            return "FLAG"
        else:
            return "BLOCK"

decision = Decision()
