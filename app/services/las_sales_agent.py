from app.services.base_sales_agent import BaseSalesAgent
from app.models.lending_models import LASApplication, BaseLoanApplication
from app.models.common_models import ApplicantProfile, BureauProfile
from app.services.emi_engine import calculate_emi
from app.core.config_loader import ConfigLoader

class LASSalesAgent(BaseSalesAgent):
    """
    Loan Against Securities Sales Agent - Front of funnel
    
    Role: LTV/haircut on portfolio_value by securities type
    Inputs: Raw application with portfolio details
    Rules: Uses offer_mart.json and lending_rules.json for LTV by securities type
    Handoff: To EligibilityAgent with haircut-adjusted offers
    """
    
    def __init__(self):
        self.config = ConfigLoader()
        self.las_config = self.config.load("offer_mart").get("LOAN_AGAINST_SECURITIES", {})
        self.ltv_rules = self.config.load("lending_rules").get("ltv_settings", {}).get("LOAN_AGAINST_SECURITIES", {})
    
    def collect_and_normalize(self, raw_payload: dict) -> BaseLoanApplication:
        applicant = ApplicantProfile(**raw_payload["applicant"])
        bureau = BureauProfile(**raw_payload["bureau"])
        
        return LASApplication(
            amount=raw_payload["amount"],
            tenure_months=raw_payload["tenure_months"],
            purpose=raw_payload.get("purpose"),
            applicant=applicant,
            bureau=bureau,
            portfolio_value=raw_payload["portfolio_value"],
            securities_type=raw_payload["securities_type"]
        )
    
    def compute_initial_offers(self, app: BaseLoanApplication) -> dict:
        """
        Offers based on securities type and haircut/LTV
        """
        if not isinstance(app, LASApplication):
            return {}
        
        base_rate = self.las_config.get("base_rate", 9.5)
        
        # LTV based on securities type
        ltv_map = {
            "MUTUAL_FUNDS": self.ltv_rules.get("mutual_funds", 0.50),
            "SHARES": self.ltv_rules.get("shares", 0.50),
            "BONDS": self.ltv_rules.get("bonds", 0.70)
        }
        
        max_ltv = ltv_map.get(app.securities_type, 0.50)
        max_amount = min(app.amount, app.portfolio_value * max_ltv)
        
        tenure_options = self.las_config.get("tenure_options", [12, 24, 36, 48])
        
        # Generate offers
        offers = []
        
        # 1. Conservative (lower LTV)
        conservative_ltv = max_ltv - 0.10
        conservative_amount = app.portfolio_value * conservative_ltv
        offers.append({
            "type": "CONSERVATIVE",
            "amount": conservative_amount,
            "ltv": conservative_ltv,
            "haircut": 1 - conservative_ltv,
            "tenure_months": 24,
            "rate": base_rate - 0.25,
            "emi": calculate_emi(conservative_amount, base_rate - 0.25, 24)
        })
        
        # 2. Standard
        standard_ltv = max_ltv - 0.05
        standard_amount = app.portfolio_value * standard_ltv
        offers.append({
            "type": "STANDARD",
            "amount": standard_amount,
            "ltv": standard_ltv,
            "haircut": 1 - standard_ltv,
            "tenure_months": 36,
            "rate": base_rate,
            "emi": calculate_emi(standard_amount, base_rate, 36)
        })
        
        # 3. Maximum LTV
        offers.append({
            "type": "MAXIMUM",
            "amount": max_amount,
            "ltv": max_ltv,
            "haircut": 1 - max_ltv,
            "tenure_months": 36,
            "rate": base_rate,
            "emi": calculate_emi(max_amount, base_rate, 36)
        })
        
        return {
            "product": "LOAN_AGAINST_SECURITIES",
            "portfolio_value": app.portfolio_value,
            "securities_type": app.securities_type,
            "max_ltv": max_ltv,
            "base_rate": base_rate,
            "offers": offers,
            "tenure_options": tenure_options,
            "processing_fee_pct": self.las_config.get("processing_fee_pct", 1.0)
        }
    
    def negotiate_terms(self, app: BaseLoanApplication, customer_prefs: dict) -> dict:
        offers = self.compute_initial_offers(app)
        
        preferred_tenure = customer_prefs.get("tenure_months", app.tenure_months)
        preferred_amount = customer_prefs.get("amount", app.amount)
        
        # Ensure LTV within limits
        max_amount = app.portfolio_value * offers["max_ltv"]
        adjusted_amount = min(preferred_amount, max_amount)
        
        ltv = adjusted_amount / app.portfolio_value
        rate = offers["base_rate"]
        
        emi = calculate_emi(adjusted_amount, rate, preferred_tenure)
        
        return {
            "negotiated_amount": round(adjusted_amount, 2),
            "negotiated_tenure": preferred_tenure,
            "ltv": round(ltv, 4),
            "haircut": round(1 - ltv, 4),
            "rate": rate,
            "emi": emi,
            "processing_fee": round(adjusted_amount * (offers["processing_fee_pct"] / 100), 2)
        }
