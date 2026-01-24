import json
from pathlib import Path
from app.services.emi_engine import generate_schedule

def get_loan_account(loan_id: str) -> dict:
    data_path = Path(__file__).parent.parent / "data" / "accounts.json"
    if data_path.exists():
        with open(data_path) as f:
            accounts = json.load(f)
            for account in accounts:
                if account.get("loan_id") == loan_id:
                    return account
    return {}

def generate_statement(loan_id: str) -> dict:
    account = get_loan_account(loan_id)
    if not account:
        return {"error": "Loan account not found"}
    
    return {
        "loan_id": loan_id,
        "customer_id": account.get("customer_id"),
        "loan_type": account.get("loan_type"),
        "sanctioned_amount": account.get("sanctioned_amount"),
        "outstanding_principal": account.get("outstanding_principal"),
        "emi_amount": account.get("emi_amount"),
        "next_due_date": account.get("next_due_date"),
        "overdue_amount": account.get("overdue_amount", 0),
        "total_paid": account.get("total_paid", 0),
        "status": account.get("status")
    }

def get_repayment_schedule(loan_id: str) -> list[dict]:
    account = get_loan_account(loan_id)
    if not account:
        return []
    
    principal = account.get("outstanding_principal", 0)
    rate = account.get("interest_rate", 12.0)
    tenure = account.get("remaining_tenure_months", 12)
    
    return generate_schedule(principal, rate, tenure)

def calculate_foreclosure(loan_id: str) -> dict:
    account = get_loan_account(loan_id)
    if not account:
        return {"error": "Loan account not found"}
    
    outstanding = account.get("outstanding_principal", 0)
    foreclosure_charges = outstanding * 0.04  # 4% foreclosure charge
    
    return {
        "loan_id": loan_id,
        "outstanding_principal": outstanding,
        "foreclosure_charges": foreclosure_charges,
        "total_foreclosure_amount": outstanding + foreclosure_charges,
        "waiver_available": foreclosure_charges * 0.5 if account.get("tenure_completed_months", 0) > 12 else 0
    }
