from typing import Dict, Any
import json
import logging
import httpx
from agents.base_agent import BaseAgent
from config import settings

logger = logging.getLogger(__name__)

class ScamAgent(BaseAgent):
    def __init__(self):
        super().__init__("scam_agent")
        self.api_key = settings.GEMINI_API_KEY
        self.api_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={self.api_key}"

    async def analyze(self, transaction: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calls Gemini API via HTTPX
        Analyze for social engineering, urgency language, scam patterns
        """
        if not self.api_key:
            # Fallback logic if API key is missing
            notes = (transaction.get('transaction_notes') or '').lower()
            score = 0
            reasons = []
            
            scam_keywords = {
                "urgent": 30, "immediately": 30, "lottery": 80, "winner": 70, 
                "tech support": 90, "microsoft": 50, "police": 60, "cbi": 80,
                "kyc update": 70, "blocked": 40, "reward": 50, "prize": 70
            }
            
            for word, s in scam_keywords.items():
                if word in notes:
                    score += s
                    reasons.append(f"Scam keyword detected: '{word}'")
            
            if not reasons:
                score = 10
                reasons = ["No obvious scam patterns in notes"]
                
            return {
                "score": min(score, 100), 
                "reasons": reasons, 
                "agent": self.name
            }

        notes = transaction.get('transaction_notes', '')
        merchant = transaction.get('merchant_name', '')
        amount = transaction.get('amount', 0)
        receiver = context.get('receiver', {})
        receiver_risk = receiver.get('risk_score', 0)
        channel = transaction.get('channel', '')

        prompt = f"""
        Analyze the following transaction for potential scams, social engineering, or urgency language:
        - Merchant: {merchant}
        - Notes: {notes}
        - Amount: {amount}
        - Receiver Risk Score: {receiver_risk}
        - Channel: {channel}

        Scam Patterns to look for:
        1. Urgency: "Pay now or account will be blocked"
        2. Impersonation: "Calling from Bank/Police/Tax Office"
        3. Lottery/Prize: "You won 1 Crore, pay processing fee"
        4. Tech Support: "Your PC has a virus, pay for remote cleanup"
        5. KYC/Electricity: "Update KYC immediately or power will be cut"

        Respond strictly in JSON format with:
        {{
            "score": 0-100,
            "reason": "concise explanation of the scam type found"
        }}
        """

        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "response_mime_type": "application/json",
            }
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(self.api_url, json=payload)
                response.raise_for_status()
                data = response.json()
                
                # Gemini returns text in candidates[0].content.parts[0].text
                text_response = data['candidates'][0]['content']['parts'][0]['text']
                result = json.loads(text_response)
                
                return {
                    "score": result.get('score', 0),
                    "reasons": [result.get('reason', 'Analyzed via Gemini')],
                    "agent": self.name
                }
        except Exception as e:
            logger.error(f"Scam agent error: {e}")
            # Use fallback keyword logic on API failure
            notes_lower = notes.lower()
            score = 0
            reasons = [f"Gemini API Error: {str(e)} - used fallback keywords"]
            
            scam_keywords = {
                "urgent": 30, "immediately": 30, "lottery": 80, "winner": 70, 
                "tech support": 90, "microsoft": 50, "police": 60, "cbi": 80,
                "kyc update": 70, "blocked": 40, "reward": 50, "prize": 70
            }
            
            for word, s in scam_keywords.items():
                if word in notes_lower:
                    score += s
                    reasons.append(f"Scam keyword detected: '{word}'")
            
            if score == 0:
                score = 40
            
            return {
                "score": min(score, 100), 
                "reasons": reasons, 
                "agent": self.name
            }
