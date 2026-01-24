from app.services.base_sales_agent import BaseSalesAgent
from app.models.lending_models import VehicleLoanApplication, BaseLoanApplication
from app.models.common_models import ApplicantProfile, BureauProfile
from app.services.emi_engine import calculate_emi
from app.core.config_loader import ConfigLoader

class VehicleSalesAgent(BaseSalesAgent):
    """
    Vehicle Loan Sales Agent - Front of funnel
    
    Role: Handles USED_CAR and TWO_WHEELER with LTV based on asset_value and down_payment
    Inputs: Raw application with vehicle details
    Rules: Uses offer_mart.json and lending_rules.json for LTV by vehicle type
    Handoff: To EligibilityAgent with LTV-compliant offers
    """
    
    def __init__(self):
        self.config = ConfigLoader()
        self.vehicle_config = self.config.load("offer_mart").get("VEHICLE_LOAN", {})
        self.ltv_rules = self.config.load("lending_rules").get("ltv_settings", {}).get("VEHICLE_LOAN", {})
    
    def collect_and_normalize(self, raw_payload: dict) -> BaseLoanApplication:
        applicant = ApplicantProfile(**raw_payload["applicant"])
        bureau = BureauProfile(**raw_payload["bureau"])
        
        return VehicleLoanApplication(
            amount=raw_payload["amount"],
            tenure_months=raw_payload["tenure_months"],
            purpose=raw_payload.get("purpose"),
            applicant=applicant,
            bureau=bureau,
            vehicle_type=raw_payload["vehicle_type"],
            asset_value=raw_payload["asset_value"],
            down_payment=raw_payload["down_payment"]
        )
    
    def compute_initial_offers(self, app: BaseLoanApplication) -> dict:
        """
        Offers based on vehicle type and LTV limits
        """
        if not isinstance(app, VehicleLoanApplication):
            return {}
        
        # Rate based on vehicle type
        if app.vehicle_type == "TWO_WHEELER":
            base_rate = 9.5
            max_ltv = self.ltv_rules.get("two_wheeler", 0.85)
        else:  # USED_CAR
            base_rate = 11.0
            max_ltv = self.ltv_rules.get("used_car", 0.80)
        
        max_amount = min(app.amount, app.asset_value * max_ltv)
        min_down_payment = app.asset_value * (1 - max_ltv)
        
        tenure_options = self.vehicle_config.get("tenure_options", [12, 24, 36, 48, 60])
        
        # Generate offers
        offers = []
        
        # 1. Standard LTV
        standard_ltv = max_ltv - 0.05
        standard_amount = app.asset_value * standard_ltv
        offers.append({
            "type": "STANDARD",
            "amount": standard_amount,
            "ltv": standard_ltv,
            "tenure_months": 36,
            "rate": base_rate,
            "emi": calculate_emi(standard_amount, base_rate, 36),
            "down_payment": app.asset_value - standard_amount
        })
        
        # 2. Low EMI (longer tenure)
        offers.append({
            "type": "LOW_EMI",
            "amount": standard_amount,
            "ltv": standard_ltv,
            "tenure_months": 48,
            "rate": base_rate,
            "emi": calculate_emi(standard_amount, base_rate, 48),
            "down_payment": app.asset_value - standard_amount
        })
        
        # 3. Maximum LTV
        offers.append({
            "type": "MAXIMUM",
            "amount": max_amount,
            "ltv": max_ltv,
            "tenure_months": 48,
            "rate": base_rate + 0.25,
            "emi": calculate_emi(max_amount, base_rate + 0.25, 48),
            "down_payment": app.asset_value - max_amount
        })
        
        return {
            "product": "VEHICLE_LOAN",
            "vehicle_type": app.vehicle_type,
            "asset_value": app.asset_value,
            "max_ltv": max_ltv,
            "min_down_payment": min_down_payment,
            "base_rate": base_rate,
            "offers": offers,
            "tenure_options": tenure_options,
            "processing_fee_pct": self.vehicle_config.get("processing_fee_pct", 1.5)
        }
    
    def negotiate_terms(self, app: BaseLoanApplication, customer_prefs: dict) -> dict:
        offers = self.compute_initial_offers(app)
        
        preferred_tenure = customer_prefs.get("tenure_months", app.tenure_months)
        preferred_amount = customer_prefs.get("amount", app.amount)
        
        # Ensure LTV within limits
        max_amount = offers["asset_value"] * offers["max_ltv"]
        adjusted_amount = min(preferred_amount, max_amount)
        
        ltv = adjusted_amount / offers["asset_value"]
        rate = offers["base_rate"] if ltv < offers["max_ltv"] else offers["base_rate"] + 0.25
        
        emi = calculate_emi(adjusted_amount, rate, preferred_tenure)
        
        return {
            "negotiated_amount": round(adjusted_amount, 2),
            "negotiated_tenure": preferred_tenure,
            "ltv": round(ltv, 4),
            "rate": rate,
            "emi": emi,
            "down_payment": round(offers["asset_value"] - adjusted_amount, 2),
            "processing_fee": round(adjusted_amount * (offers["processing_fee_pct"] / 100), 2)
        }
