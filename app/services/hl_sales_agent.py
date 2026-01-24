from app.services.base_sales_agent import BaseSalesAgent
from app.models.lending_models import HomeLoanApplication, BaseLoanApplication
from app.models.common_models import ApplicantProfile, BureauProfile
from app.services.emi_engine import calculate_emi
from app.core.config_loader import ConfigLoader

class HLSalesAgent(BaseSalesAgent):
    """
    Home Loan Sales Agent - Front of funnel
    
    Role: Focus on property_value, LTV, long tenure scenarios
    Inputs: Raw application with property details
    Rules: Uses offer_mart.json and lending_rules.json for LTV limits
    Handoff: To EligibilityAgent with shaped LTV/tenure offers
    """
    
    def __init__(self):
        self.config = ConfigLoader()
        self.hl_config = self.config.load("offer_mart").get("HOME_LOAN", {})
        self.ltv_rules = self.config.load("lending_rules").get("ltv_settings", {}).get("HOME_LOAN", {})
    
    def collect_and_normalize(self, raw_payload: dict) -> BaseLoanApplication:
        applicant = ApplicantProfile(**raw_payload["applicant"])
        bureau = BureauProfile(**raw_payload["bureau"])
        
        return HomeLoanApplication(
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
        Initial offers are different LTV/tenure scenarios
        """
        if not isinstance(app, HomeLoanApplication):
            return {}
        
        base_rate = self.hl_config.get("base_rate", 8.5)
        
        # LTV calculation
        max_ltv = self.ltv_rules.get("max_ltv_below_30L", 0.80) if app.property_value <= 3000000 else self.ltv_rules.get("max_ltv_above_30L", 0.75)
        requested_ltv = app.amount / app.property_value
        
        # Adjust rate based on LTV
        if requested_ltv > 0.75:
            base_rate += 0.25
        
        tenure_options = self.hl_config.get("tenure_options", [120, 180, 240, 300])
        
        # Generate 3 LTV/tenure scenarios
        offers = []
        
        # Scenario 1: Conservative LTV, standard tenure
        conservative_ltv = min(0.70, max_ltv)
        conservative_amount = app.property_value * conservative_ltv
        offers.append({
            "type": "CONSERVATIVE",
            "amount": conservative_amount,
            "ltv": conservative_ltv,
            "tenure_months": 240,
            "rate": base_rate - 0.25,
            "emi": calculate_emi(conservative_amount, base_rate - 0.25, 240),
            "down_payment": app.property_value - conservative_amount
        })
        
        # Scenario 2: Balanced LTV, longer tenure
        balanced_ltv = min(0.75, max_ltv)
        balanced_amount = app.property_value * balanced_ltv
        offers.append({
            "type": "BALANCED",
            "amount": balanced_amount,
            "ltv": balanced_ltv,
            "tenure_months": 240,
            "rate": base_rate,
            "emi": calculate_emi(balanced_amount, base_rate, 240),
            "down_payment": app.property_value - balanced_amount
        })
        
        # Scenario 3: Maximum LTV, longest tenure
        max_amount = min(app.amount, app.property_value * max_ltv)
        offers.append({
            "type": "MAXIMUM",
            "amount": max_amount,
            "ltv": max_amount / app.property_value,
            "tenure_months": max(tenure_options),
            "rate": base_rate if max_amount / app.property_value <= 0.75 else base_rate + 0.25,
            "emi": calculate_emi(max_amount, base_rate if max_amount / app.property_value <= 0.75 else base_rate + 0.25, max(tenure_options)),
            "down_payment": app.property_value - max_amount
        })
        
        return {
            "product": "HOME_LOAN",
            "property_value": app.property_value,
            "max_ltv": max_ltv,
            "base_rate": base_rate,
            "offers": offers,
            "tenure_options": tenure_options,
            "processing_fee_pct": self.hl_config.get("processing_fee_pct", 0.5)
        }
    
    def negotiate_terms(self, app: BaseLoanApplication, customer_prefs: dict) -> dict:
        offers = self.compute_initial_offers(app)
        
        preferred_tenure = customer_prefs.get("tenure_months", app.tenure_months)
        preferred_amount = customer_prefs.get("amount", app.amount)
        
        # Ensure LTV within limits
        max_ltv = offers["max_ltv"]
        adjusted_amount = min(preferred_amount, app.property_value * max_ltv)
        
        ltv = adjusted_amount / app.property_value
        rate = offers["base_rate"] if ltv <= 0.75 else offers["base_rate"] + 0.25
        
        emi = calculate_emi(adjusted_amount, rate, preferred_tenure)
        
        return {
            "negotiated_amount": round(adjusted_amount, 2),
            "negotiated_tenure": preferred_tenure,
            "ltv": round(ltv, 4),
            "rate": rate,
            "emi": emi,
            "down_payment": round(app.property_value - adjusted_amount, 2),
            "processing_fee": round(adjusted_amount * (offers["processing_fee_pct"] / 100), 2)
        }
