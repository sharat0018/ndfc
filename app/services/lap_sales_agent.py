from app.services.base_sales_agent import BaseSalesAgent
from app.models.lending_models import LAPApplication, BaseLoanApplication
from app.models.common_models import ApplicantProfile, BureauProfile
from app.services.emi_engine import calculate_emi
from app.core.config_loader import ConfigLoader

class LAPSalesAgent(BaseSalesAgent):
    """
    Loan Against Property Sales Agent - Front of funnel
    
    Role: LTV based on property_value, property type (residential/commercial)
    Inputs: Raw application with property details
    Rules: Uses offer_mart.json and lending_rules.json for LTV by property type
    Handoff: To EligibilityAgent with LTV-compliant offers
    """
    
    def __init__(self):
        self.config = ConfigLoader()
        self.lap_config = self.config.load("offer_mart").get("LOAN_AGAINST_PROPERTY", {})
        self.ltv_rules = self.config.load("lending_rules").get("ltv_settings", {}).get("LOAN_AGAINST_PROPERTY", {})
    
    def collect_and_normalize(self, raw_payload: dict) -> BaseLoanApplication:
        applicant = ApplicantProfile(**raw_payload["applicant"])
        bureau = BureauProfile(**raw_payload["bureau"])
        
        return LAPApplication(
            amount=raw_payload["amount"],
            tenure_months=raw_payload["tenure_months"],
            purpose=raw_payload.get("purpose"),
            applicant=applicant,
            bureau=bureau,
            property_value=raw_payload["property_value"],
            property_city=raw_payload["property_city"],
            property_type=raw_payload["property_type"],
            ltv_requested=raw_payload.get("ltv_requested")
        )
    
    def compute_initial_offers(self, app: BaseLoanApplication) -> dict:
        """
        Offers based on property type and LTV limits
        """
        if not isinstance(app, LAPApplication):
            return {}
        
        base_rate = self.lap_config.get("base_rate", 10.5)
        
        # LTV limits by property type
        max_ltv = self.ltv_rules.get("residential", 0.65) if app.property_type == "residential" else self.ltv_rules.get("commercial", 0.55)
        max_amount = min(app.amount, app.property_value * max_ltv)
        
        tenure_options = self.lap_config.get("tenure_options", [60, 120, 180, 240])
        
        # Generate offers
        offers = []
        
        # 1. Conservative LTV
        conservative_ltv = max_ltv - 0.10
        conservative_amount = app.property_value * conservative_ltv
        offers.append({
            "type": "CONSERVATIVE",
            "amount": conservative_amount,
            "ltv": conservative_ltv,
            "tenure_months": 180,
            "rate": base_rate - 0.25,
            "emi": calculate_emi(conservative_amount, base_rate - 0.25, 180)
        })
        
        # 2. Balanced LTV
        balanced_ltv = max_ltv - 0.05
        balanced_amount = app.property_value * balanced_ltv
        offers.append({
            "type": "BALANCED",
            "amount": balanced_amount,
            "ltv": balanced_ltv,
            "tenure_months": 180,
            "rate": base_rate,
            "emi": calculate_emi(balanced_amount, base_rate, 180)
        })
        
        # 3. Maximum LTV
        offers.append({
            "type": "MAXIMUM",
            "amount": max_amount,
            "ltv": max_ltv,
            "tenure_months": 240,
            "rate": base_rate,
            "emi": calculate_emi(max_amount, base_rate, 240)
        })
        
        return {
            "product": "LOAN_AGAINST_PROPERTY",
            "property_value": app.property_value,
            "property_type": app.property_type,
            "max_ltv": max_ltv,
            "base_rate": base_rate,
            "offers": offers,
            "tenure_options": tenure_options,
            "processing_fee_pct": self.lap_config.get("processing_fee_pct", 1.0)
        }
    
    def negotiate_terms(self, app: BaseLoanApplication, customer_prefs: dict) -> dict:
        offers = self.compute_initial_offers(app)
        
        preferred_tenure = customer_prefs.get("tenure_months", app.tenure_months)
        preferred_amount = customer_prefs.get("amount", app.amount)
        
        # Ensure LTV within limits
        max_amount = app.property_value * offers["max_ltv"]
        adjusted_amount = min(preferred_amount, max_amount)
        
        ltv = adjusted_amount / app.property_value
        rate = offers["base_rate"]
        
        emi = calculate_emi(adjusted_amount, rate, preferred_tenure)
        
        return {
            "negotiated_amount": round(adjusted_amount, 2),
            "negotiated_tenure": preferred_tenure,
            "ltv": round(ltv, 4),
            "rate": rate,
            "emi": emi,
            "processing_fee": round(adjusted_amount * (offers["processing_fee_pct"] / 100), 2)
        }
