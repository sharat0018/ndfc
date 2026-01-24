from pydantic import BaseModel

class FraudCheckResult(BaseModel):
    suspected_tampering: bool = False
    salary_mismatch_pct: float = 0.0
    statement_inconsistency: bool = False
    flags: list[str] = []

def check_fraud(applicant_data: dict) -> FraudCheckResult:
    result = FraudCheckResult()
    
    # Simulate fraud checks
    if applicant_data.get("doc_quality_score", 100) < 60:
        result.suspected_tampering = True
        result.flags.append("LOW_DOC_QUALITY")
    
    declared_income = applicant_data.get("declared_income", 0)
    bank_avg_credits = applicant_data.get("bank_avg_credits", 0)
    
    if declared_income > 0 and bank_avg_credits > 0:
        mismatch = abs(declared_income - bank_avg_credits) / declared_income * 100
        result.salary_mismatch_pct = mismatch
        if mismatch > 20:
            result.flags.append("SALARY_MISMATCH")
    
    if applicant_data.get("statement_gaps", False):
        result.statement_inconsistency = True
        result.flags.append("STATEMENT_INCONSISTENCY")
    
    return result

def requires_manual_review(fraud_result: FraudCheckResult) -> bool:
    return (fraud_result.suspected_tampering or 
            fraud_result.salary_mismatch_pct > 20 or 
            fraud_result.statement_inconsistency)
