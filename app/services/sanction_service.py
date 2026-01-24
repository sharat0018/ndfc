from datetime import datetime
from pydantic import BaseModel
from app.models.common_models import UnderwritingDecision
from app.models.lending_models import BaseLoanApplication

class KeyFactsStatement(BaseModel):
    principal_amount: float
    rate: float
    tenure_months: int
    processing_fee: float
    other_charges: float
    total_amount_payable: float
    apr: float
    repayment_frequency: str

def generate_sanction_letter(app: BaseLoanApplication, decision: UnderwritingDecision) -> dict:
    kfs = generate_kfs(app, decision)
    processing_fee = decision.approved_amount * 0.02 if decision.approved_amount else 0
    insurance_charges = decision.approved_amount * 0.0025 if decision.approved_amount else 0
    total_payable = (decision.proposed_emi * app.tenure_months) if decision.proposed_emi else 0
    
    return {
        "sanction_id": f"TCFS/SAN/{datetime.now().strftime('%Y%m%d')}/{datetime.now().strftime('%H%M%S')}",
        "sanction_date": datetime.now().strftime('%d-%b-%Y'),
        "customer_name": app.applicant.name,
        "customer_address": "As per application",
        "customer_contact": app.applicant.customer_id,
        "loan_type": app.loan_type.replace('_', ' ').title(),
        "sanctioned_amount": decision.approved_amount,
        "tenure_months": app.tenure_months,
        "rate_of_interest": decision.base_rate,
        "emi_amount": decision.proposed_emi,
        "processing_fee": processing_fee,
        "insurance_charges": insurance_charges,
        "disbursement_mode": "Direct Credit to Bank Account",
        "total_amount_payable": total_payable,
        "terms_conditions": [
            "Sanction based on documents submitted and verification completed",
            "Any mismatch or discrepancy may result in cancellation or modification",
            "Borrower must review and acknowledge the Key Facts Statement (KFS)",
            "Prepayment or foreclosure charges apply as per company policy",
            "All repayments must be made on or before the due date"
        ],
        "enclosures": [
            "Key Facts Statement (KFS)",
            "Terms & Conditions (T&C)",
            "Repayment Schedule",
            "Acknowledgment Copy"
        ],
        "validity_days": 30,
        "company_name": "TATA CAPITAL FINANCIAL SERVICES LIMITED",
        "registered_office": "One Forbes, Dr. V. B. Gandhi Marg, Fort, Mumbai – 400001",
        "kfs": kfs.dict(),
        "kfs_generated": True
    }

def generate_kfs(app: BaseLoanApplication, decision: UnderwritingDecision) -> KeyFactsStatement:
    processing_fee = decision.approved_amount * 0.02 if decision.approved_amount else 0
    total_interest = (decision.proposed_emi * app.tenure_months) - decision.approved_amount if decision.approved_amount and decision.proposed_emi else 0
    other_charges = 0
    
    return KeyFactsStatement(
        principal_amount=decision.approved_amount or 0,
        rate=decision.base_rate,
        tenure_months=app.tenure_months,
        processing_fee=processing_fee,
        other_charges=other_charges,
        total_amount_payable=(decision.approved_amount or 0) + total_interest + processing_fee,
        apr=decision.base_rate + 0.5,
        repayment_frequency="MONTHLY"
    )
