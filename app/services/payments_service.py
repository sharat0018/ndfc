from datetime import datetime

def create_mandate(loan_id: str, customer_id: str, emi_amount: float, bank_account: str) -> dict:
    return {
        "mandate_id": f"MND{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "loan_id": loan_id,
        "customer_id": customer_id,
        "emi_amount": emi_amount,
        "bank_account": bank_account,
        "status": "PENDING",
        "created_at": datetime.now().isoformat()
    }

def process_payment(loan_id: str, amount: float, payment_mode: str) -> dict:
    return {
        "payment_id": f"PAY{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "loan_id": loan_id,
        "amount": amount,
        "payment_mode": payment_mode,
        "status": "SUCCESS",
        "timestamp": datetime.now().isoformat()
    }
