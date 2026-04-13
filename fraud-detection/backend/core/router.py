from typing import List, Dict, Any

class Router:
    @staticmethod
    def route(transaction: Dict[str, Any], context: Dict[str, Any]) -> List[str]:
        """
        Determines which agents should be triggered based on transaction flags.
        """
        customer = context.get('customer', {})
        device = context.get('device', {})
        velocity = context.get('velocity', {})
        
        flags = []
        agents_to_trigger = ["transaction_agent", "behavior_agent"] # Always run basic and behavior agents

        # Logic for "unusual_amount"
        avg_amt = customer.get('avg_txn_amount', 0)
        amount = transaction.get('amount', 0)
        if avg_amt > 0 and amount > avg_amt * 2:
            flags.append("unusual_amount")
            agents_to_trigger.extend(["behavior_agent", "scam_agent"])

        # Logic for "new_device"
        if not device or not device.get('is_trusted', False):
            flags.append("new_device")
            agents_to_trigger.extend(["ato_agent", "graph_agent"])

        # Logic for "high_velocity"
        if velocity.get('window_1hr_count', 0) >= 3:
            flags.append("high_velocity")
            agents_to_trigger.extend(["velocity_agent", "graph_agent"])

        # Logic for "new_receiver"
        usual_receivers = customer.get('usual_receivers', [])
        receiver_id = transaction.get('receiver_id')
        if usual_receivers and str(receiver_id) not in usual_receivers:
            flags.append("new_receiver")
            agents_to_trigger.extend(["scam_agent", "graph_agent"])

        # Cold Start: If user has NO history or is very new, increase scrutiny
        if not customer.get('avg_txn_amount') or customer.get('account_age_days', 0) < 1:
            flags.append("new_account_scrutiny")
            agents_to_trigger.extend(["behavior_agent", "scam_agent", "graph_agent"])

        # Notes based triggers
        notes = (transaction.get('transaction_notes') or "").lower()
        if any(word in notes for word in ["urgent", "quickly", "now", "help", "verify", "prize", "won", "offer"]):
            flags.append("scam_pattern")
            agents_to_trigger.append("scam_agent")

        # Deduplicate agents
        return list(set(agents_to_trigger)), flags

router = Router()
