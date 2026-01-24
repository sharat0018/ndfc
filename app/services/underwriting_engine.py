from app.models.common_models import UnderwritingDecision
from app.models.lending_models import BaseLoanApplication
from app.services.emi_engine import calculate_emi
from app.services.income_evaluator import IncomeEvaluation
from app.services.fraud_checker import FraudCheckResult

def run_common_underwriting(
    app: BaseLoanApplication,
    annual_rate: float,
    income_eval: IncomeEvaluation,
    fraud_eval: FraudCheckResult
) -> UnderwritingDecision:
    
    reason_codes = []
    score = app.bureau.credit_score
    
    # Credit score check
    if score < 700:
        return UnderwritingDecision(
            decision="REJECT",
            base_rate=annual_rate,
            rate_min=annual_rate,
            rate_max=annual_rate + 2,
            reason_codes=["LOW_SCORE"]
        )
    
    # DPD and bounce checks
    if app.bureau.dpd_months >= 2:
        return UnderwritingDecision(
            decision="REJECT",
            base_rate=annual_rate,
            rate_min=annual_rate,
            rate_max=annual_rate + 2,
            reason_codes=["HIGH_DPD"]
        )
    
    if app.bureau.bounce_count >= 2:
        return UnderwritingDecision(
            decision="REJECT",
            base_rate=annual_rate,
            rate_min=annual_rate,
            rate_max=annual_rate + 2,
            reason_codes=["MULTIPLE_BOUNCES"]
        )
    
    # Fraud check
    if fraud_eval.suspected_tampering or fraud_eval.salary_mismatch_pct > 20 or fraud_eval.statement_inconsistency:
        return UnderwritingDecision(
            decision="MANUAL_REVIEW",
            base_rate=annual_rate,
            rate_min=annual_rate,
            rate_max=annual_rate + 2,
            reason_codes=["FRAUD_FLAG"] + fraud_eval.flags
        )
    
    # Calculate EMI and FOIR
    proposed_emi = calculate_emi(app.amount, annual_rate, app.tenure_months)
    total_emi = app.applicant.existing_emi + proposed_emi
    foir = (total_emi / income_eval.effective_income) * 100
    
    # FOIR checks
    if foir >= 50:
        return UnderwritingDecision(
            decision="REJECT",
            foir=foir,
            proposed_emi=proposed_emi,
            base_rate=annual_rate,
            rate_min=annual_rate,
            rate_max=annual_rate + 2,
            reason_codes=["FOIR_TOO_HIGH"]
        )
    
    if foir > 40:
        reason_codes.append("HIGH_FOIR_CONDITIONAL")
    
    # Score band 700-740
    if 700 <= score < 740:
        if foir < 40:
            reason_codes.append("SCORE_700_740")
        else:
            return UnderwritingDecision(
                decision="CONDITIONAL",
                foir=foir,
                proposed_emi=proposed_emi,
                base_rate=annual_rate,
                rate_min=annual_rate,
                rate_max=annual_rate + 2,
                approved_amount=app.amount,
                reason_codes=["SCORE_700_740", "HIGH_FOIR_CONDITIONAL"]
            )
    
    # Income stability checks
    if not income_eval.is_stable:
        reason_codes.extend(income_eval.flags)
        if "NEW_BUSINESS" in income_eval.flags or "CASH_HEAVY_BUSINESS" in income_eval.flags:
            return UnderwritingDecision(
                decision="MANUAL_REVIEW",
                foir=foir,
                proposed_emi=proposed_emi,
                base_rate=annual_rate,
                rate_min=annual_rate,
                rate_max=annual_rate + 2,
                approved_amount=app.amount,
                reason_codes=reason_codes
            )
    
    # Recent delinquency
    if app.bureau.recent_delinquency:
        reason_codes.append("RECENT_DELINQUENCY")
        return UnderwritingDecision(
            decision="CONDITIONAL",
            foir=foir,
            proposed_emi=proposed_emi,
            base_rate=annual_rate,
            rate_min=annual_rate,
            rate_max=annual_rate + 2,
            approved_amount=app.amount,
            reason_codes=reason_codes
        )
    
    # Approve
    decision = "CONDITIONAL" if reason_codes else "APPROVE"
    if not reason_codes:
        reason_codes.append("FOIR_OK")
    
    return UnderwritingDecision(
        decision=decision,
        foir=foir,
        proposed_emi=proposed_emi,
        base_rate=annual_rate,
        rate_min=annual_rate - 0.5,
        rate_max=annual_rate + 1.5,
        approved_amount=app.amount,
        reason_codes=reason_codes
    )
