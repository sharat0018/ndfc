from app.models.lending_models import BaseLoanApplication
from app.models.common_models import UnderwritingDecision
from app.services.underwriting_engine import run_common_underwriting
from app.services.income_evaluator import evaluate_income
from app.services.fraud_checker import check_fraud

class UnderwritingAgent:
    def underwrite(self, app: BaseLoanApplication, base_rate: float) -> UnderwritingDecision:
        # Evaluate income
        income_eval = evaluate_income(app)
        
        # Fraud check
        fraud_data = {
            "declared_income": app.applicant.monthly_income,
            "bank_avg_credits": app.applicant.monthly_income * 0.95,
            "doc_quality_score": 85,
            "statement_gaps": False
        }
        fraud_eval = check_fraud(fraud_data)
        
        # Run common underwriting
        decision = run_common_underwriting(app, base_rate, income_eval, fraud_eval)
        
        # Product-specific adjustments
        decision = self._apply_product_rules(app, decision)
        
        return decision
    
    def _apply_product_rules(self, app: BaseLoanApplication, decision: UnderwritingDecision) -> UnderwritingDecision:
        # Home Loan specific
        if app.loan_type == "HOME_LOAN":
            if decision.decision == "APPROVE" and app.applicant.age > 55:
                decision.reason_codes.append("AGE_ABOVE_55")
                decision.decision = "CONDITIONAL"
        
        # Business Loan specific
        elif app.loan_type == "BUSINESS_LOAN":
            if decision.decision == "APPROVE" and app.applicant.segment == "SELF_EMPLOYED":
                if app.applicant.job_tenure_months < 24:
                    decision.reason_codes.append("BUSINESS_VINTAGE_LOW")
                    decision.decision = "CONDITIONAL"
        
        return decision
