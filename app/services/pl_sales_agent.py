from app.services.base_sales_agent import BaseSalesAgent
from app.models.lending_models import PersonalLoanApplication, BaseLoanApplication
from app.models.common_models import ApplicantProfile, BureauProfile
from app.services.emi_engine import calculate_emi
from app.core.config_loader import ConfigLoader

class PLSalesAgent(BaseSalesAgent):
    """
    Personal Loan Sales Agent - Front of funnel
    
    Role: Shape loan request before eligibility & underwriting
    Inputs: Raw application payload
    Rules: Uses offer_mart.json for min/max amounts, tenures, rate matrix by score
    Handoff: To EligibilityAgent after shaping offers
    """
    
    def __init__(self):
        self.config = ConfigLoader()
        self.pl_config = self.config.load("offer_mart").get("PERSONAL_LOAN", {})
    
    def collect_and_normalize(self, raw_payload: dict) -> BaseLoanApplication:
        applicant = ApplicantProfile(**raw_payload["applicant"])
        bureau = BureauProfile(**raw_payload["bureau"])
        
        # Validate amount against config
        amount = max(self.pl_config.get("min_amount", 50000), 
                    min(raw_payload["amount"], self.pl_config.get("max_amount", 3500000)))
        
        return PersonalLoanApplication(
            amount=amount,
            tenure_months=raw_payload["tenure_months"],
            purpose=raw_payload.get("purpose"),
            applicant=applicant,
            bureau=bureau,
            channel=raw_payload.get("channel", "WEB"),
            hybrid_term_flag=raw_payload.get("hybrid_term_flag", False)
        )
    
    def compute_initial_offers(self, app: BaseLoanApplication) -> dict:
        """
        Propose 2-3 combinations:
        1. Low EMI (long tenure)
        2. Balanced
        3. Fast closure (short tenure)
        """
        # Rate matrix by score band from config
        score = app.bureau.credit_score
        rate_range = self.pl_config.get("rate_range", [10.5, 18.0])
        
        if score >= 750:
            base_rate = rate_range[0]
        elif score >= 720:
            base_rate = rate_range[0] + 1.0
        elif score >= 700:
            base_rate = rate_range[0] + 1.5
        else:
            base_rate = rate_range[0] + 2.5
        
        # Cap amount by pre-approved limit or config max
        max_amount = min(
            app.amount,
            app.bureau.pre_approved_limit if app.bureau.pre_approved_limit > 0 else self.pl_config.get("max_amount", 3500000)
        )
        
        tenure_options = self.pl_config.get("tenure_options", [12, 24, 36, 48, 60])
        
        # Generate 3 offers
        offers = []
        
        # 1. Low EMI (longest tenure)
        long_tenure = max(tenure_options)
        offers.append({
            "type": "LOW_EMI",
            "amount": max_amount,
            "tenure_months": long_tenure,
            "rate": base_rate,
            "emi": calculate_emi(max_amount, base_rate, long_tenure),
            "total_interest": (calculate_emi(max_amount, base_rate, long_tenure) * long_tenure) - max_amount
        })
        
        # 2. Balanced (middle tenure)
        mid_tenure = tenure_options[len(tenure_options) // 2]
        offers.append({
            "type": "BALANCED",
            "amount": max_amount,
            "tenure_months": mid_tenure,
            "rate": base_rate,
            "emi": calculate_emi(max_amount, base_rate, mid_tenure),
            "total_interest": (calculate_emi(max_amount, base_rate, mid_tenure) * mid_tenure) - max_amount
        })
        
        # 3. Fast closure (shortest reasonable tenure)
        short_tenure = min([t for t in tenure_options if t >= 12])
        offers.append({
            "type": "FAST_CLOSURE",
            "amount": max_amount,
            "tenure_months": short_tenure,
            "rate": base_rate - 0.25,  # Slight discount for fast closure
            "emi": calculate_emi(max_amount, base_rate - 0.25, short_tenure),
            "total_interest": (calculate_emi(max_amount, base_rate - 0.25, short_tenure) * short_tenure) - max_amount
        })
        
        return {
            "product": "PERSONAL_LOAN",
            "max_amount": max_amount,
            "base_rate": base_rate,
            "offers": offers,
            "tenure_options": tenure_options,
            "processing_fee_pct": self.pl_config.get("processing_fee_pct", 2.0),
            "pre_approved": app.bureau.pre_approved_limit > 0
        }
    
    def negotiate_terms(self, app: BaseLoanApplication, customer_prefs: dict) -> dict:
        """
        Adjust amount/tenure within config to reach FOIR ≤ 40% where possible
        """
        offers = self.compute_initial_offers(app)
        
        preferred_tenure = customer_prefs.get("tenure_months", app.tenure_months)
        preferred_amount = customer_prefs.get("amount", app.amount)
        target_foir = customer_prefs.get("target_foir", 40.0)
        
        # Validate tenure is in allowed options
        tenure_options = offers["tenure_options"]
        if preferred_tenure not in tenure_options:
            preferred_tenure = min(tenure_options, key=lambda x: abs(x - preferred_tenure))
        
        # Start with preferred amount
        adjusted_amount = min(preferred_amount, offers["max_amount"])
        rate = offers["base_rate"]
        
        # Calculate FOIR and adjust if needed
        emi = calculate_emi(adjusted_amount, rate, preferred_tenure)
        total_emi = app.applicant.existing_emi + emi
        foir = (total_emi / app.applicant.monthly_income) * 100
        
        # If FOIR > target, try to adjust
        if foir > target_foir:
            # Try extending tenure first
            for longer_tenure in sorted([t for t in tenure_options if t > preferred_tenure]):
                emi = calculate_emi(adjusted_amount, rate, longer_tenure)
                total_emi = app.applicant.existing_emi + emi
                foir = (total_emi / app.applicant.monthly_income) * 100
                if foir <= target_foir:
                    preferred_tenure = longer_tenure
                    break
            else:
                # If still high, reduce amount
                max_emi = (app.applicant.monthly_income * target_foir / 100) - app.applicant.existing_emi
                if max_emi > 0:
                    r = rate / (12 * 100)
                    adjusted_amount = max_emi * (pow(1 + r, preferred_tenure) - 1) / (r * pow(1 + r, preferred_tenure))
                    adjusted_amount = min(adjusted_amount, offers["max_amount"])
        
        final_emi = calculate_emi(adjusted_amount, rate, preferred_tenure)
        
        return {
            "negotiated_amount": round(adjusted_amount, 2),
            "negotiated_tenure": preferred_tenure,
            "rate": rate,
            "emi": final_emi,
            "foir": round(((app.applicant.existing_emi + final_emi) / app.applicant.monthly_income) * 100, 2),
            "processing_fee": round(adjusted_amount * (offers["processing_fee_pct"] / 100), 2),
            "total_interest": round((final_emi * preferred_tenure) - adjusted_amount, 2)
        }
