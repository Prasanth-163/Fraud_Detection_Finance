from models.transaction import Transaction

def check_fraud(transaction: Transaction):
    """
    Basic rule-based fraud detection engine.
    For now, it flags transactions over $1000.
    """
    is_fraud = False
    confidence_score = 0.0
    reason = "Normal transaction"

    if transaction.amount > 1000:
        is_fraud = True
        confidence_score = 0.85
        reason = "High value transaction"
    elif transaction.amount < 0:
        is_fraud = True
        confidence_score = 1.0
        reason = "Negative transaction amount"

    return {
        "is_fraud": is_fraud,
        "confidence_score": confidence_score,
        "reason": reason
    }
