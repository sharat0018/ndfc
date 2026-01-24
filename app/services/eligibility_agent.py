from app.models.lending_models import BaseLoanApplication
from app.services.emi_engine import calculate_emi
from app.core.config_loader import ConfigLoader

class EligibilityAgent:
    """
    Eligibility Agent - Pre-qualification checks
    
    Role: Quick eligibility assessment before full underwriting
    Inputs: BaseLoanApplication or simplified input
    Rules: Uses credit_score vs product_min_score, monthly_income, quick FOIR estimation
    Handoff: To VerificationAgent if eligible/borderline
    """
    
    def __init__(self):
        self.config = ConfigLoader()
        self.lending_rules = self.config.load("lending_rules")
        self.offer_mart = self.config.load("offer_mart")
    
    def check_eligibility(self, app: BaseLoanApplication, base_rate: float) -> dict:
        """
        Returns:
        - status: PRE_APPROVED | ELIGIBLE | BORDERLINE | NOT_ELIGIBLE
        - eligible_amount_range: (min_amount, max_amount)
        - pre_approved_flag: bool
        """
        
        # Credit score check
        score_bands = self.lending_rules.get("credit_score_bands", {})
        reject_below = score_bands.get("reject_below", 700)
        
        if app.bureau.credit_score < reject_below:
            return {
                "status": "NOT_ELIGIBLE",
                "reason": f"Credit score below minimum threshold ({reject_below})",
                "reason_code": "LOW_SCORE",
                "eligible_amount_range": (0, 0),
                "pre_approved_flag": False
            }
        
        # Calculate max EMI based on FOIR
        foir_thresholds = self.lending_rules.get("foir_thresholds", {})
        optimal_foir = foir_thresholds.get("optimal_foir", 35)
        conditional_foir = foir_thresholds.get("conditional_foir", 40)
        
        max_emi_optimal = (app.applicant.monthly_income * optimal_foir / 100) - app.applicant.existing_emi
        max_emi_conditional = (app.applicant.monthly_income * conditional_foir / 100) - app.applicant.existing_emi
        
        if max_emi_optimal <= 0:
            return {
                "status": "NOT_ELIGIBLE",
                "reason": "Existing EMI exceeds FOIR threshold",
                "reason_code": "FOIR_TOO_HIGH",
                "eligible_amount_range": (0, 0),
                "pre_approved_flag": False
            }
        
        # Calculate eligible amounts
        r = base_rate / (12 * 100)
        
        # Optimal eligible amount
        optimal_amount = max_emi_optimal * (pow(1 + r, app.tenure_months) - 1) / (r * pow(1 + r, app.tenure_months))
        
        # Conditional eligible amount
        conditional_amount = max_emi_conditional * (pow(1 + r, app.tenure_months) - 1) / (r * pow(1 + r, app.tenure_months))
        
        # Get product limits
        product_config = self.offer_mart.get(app.loan_type, {})
        min_amount = product_config.get("min_amount", 50000)
        max_amount = product_config.get("max_amount", 10000000)
        
        # Cap by product limits
        optimal_amount = min(optimal_amount, max_amount)
        conditional_amount = min(conditional_amount, max_amount)
        
        # Check pre-approved status
        pre_approved = app.bureau.pre_approved_limit > 0
        
        # Determine status
        if pre_approved and app.amount <= app.bureau.pre_approved_limit:
            status = "PRE_APPROVED"
            eligible_range = (min_amount, min(app.bureau.pre_approved_limit, max_amount))
        elif app.amount <= optimal_amount:
            status = "ELIGIBLE"
            eligible_range = (min_amount, optimal_amount)
        elif app.amount <= conditional_amount:
            status = "BORDERLINE"
            eligible_range = (optimal_amount, conditional_amount)
        else:
            status = "BORDERLINE"
            eligible_range = (optimal_amount, conditional_amount)
        
        return {
            "status": status,
            "eligible_amount_range": (round(eligible_range[0], 2), round(eligible_range[1], 2)),
            "pre_approved_flag": pre_approved,
            "requested_amount": app.amount,
            "max_emi_optimal": round(max_emi_optimal, 2),
            "max_emi_conditional": round(max_emi_conditional, 2),
            "proposed_emi": calculate_emi(min(app.amount, eligible_range[1]), base_rate, app.tenure_months)
        }
    
    def get_pre_approved_offers(self, customer_id: str) -> dict:
        """
        Fetch pre-approved offers for a customer
        """
        # Mock implementation - in production, query from CRM/offers database
        return {
            "customer_id": customer_id,
            "has_pre_approved": True,
            "offers": [
                {"product": "PERSONAL_LOAN", "amount": 300000, "rate": 10.5},
                {"product": "BUSINESS_LOAN", "amount": 500000, "rate": 13.0}
            ]
        }
