from app.services.base_sales_agent import BaseSalesAgent
from app.models.lending_models import BusinessLoanApplication, BaseLoanApplication
from app.models.common_models import ApplicantProfile, BureauProfile
from app.services.emi_engine import calculate_emi
from app.core.config_loader import ConfigLoader

class BLSalesAgent(BaseSalesAgent):
    """
    Business Loan Sales Agent - Front of funnel
    
    Role: Focus on turnover, working capital needs, FOIR using effective income
    Inputs: Raw application with business details
    Rules: Uses offer_mart.json, considers GST registration, business vintage
    Handoff: To EligibilityAgent with turnover-based offers
    """
    
    def __init__(self):
        self.config = ConfigLoader()
        self.bl_config = self.config.load("offer_mart").get("BUSINESS_LOAN", {})
    
    def collect_and_normalize(self, raw_payload: dict) -> BaseLoanApplication:
        applicant = ApplicantProfile(**raw_payload["applicant"])
        bureau = BureauProfile(**raw_payload["bureau"])
        
        return BusinessLoanApplication(
            amount=raw_payload["amount"],
            tenure_months=raw_payload["tenure_months"],
            purpose=raw_payload.get("purpose"),
            applicant=applicant,
            bureau=bureau,
            business_vintage_months=raw_payload["business_vintage_months"],
            avg_monthly_turnover=raw_payload["avg_monthly_turnover"],
            gst_registered=raw_payload["gst_registered"],
            cash_heavy_business=raw_payload.get("cash_heavy_business", False)
        )
    
    def compute_initial_offers(self, app: BaseLoanApplication) -> dict:
        """
        Offers based on turnover multiples and working capital needs
        """
        if not isinstance(app, BusinessLoanApplication):
            return {}
        
        base_rate = self.bl_config.get("base_rate", 14.0)
        
        # Adjust rate based on business profile
        if app.gst_registered:
            base_rate -= 1.0
        
        if app.business_vintage_months >= 36:
            base_rate -= 0.5
        
        # Max loan based on turnover (typically 10-12x monthly turnover)
        max_amount_by_turnover = app.avg_monthly_turnover * 10
        max_amount = min(app.amount, max_amount_by_turnover, self.bl_config.get("max_amount", 5000000))
        
        # Effective income for FOIR (70% of turnover as proxy)
        effective_income = app.avg_monthly_turnover * 0.7
        
        tenure_options = self.bl_config.get("tenure_options", [12, 24, 36, 48])
        
        # Generate offers
        offers = []
        
        # 1. Working capital (short tenure)
        wc_amount = min(max_amount, app.avg_monthly_turnover * 6)
        offers.append({
            "type": "WORKING_CAPITAL",
            "amount": wc_amount,
            "tenure_months": 12,
            "rate": base_rate,
            "emi": calculate_emi(wc_amount, base_rate, 12),
            "purpose": "Short-term working capital"
        })
        
        # 2. Expansion (medium tenure)
        expansion_amount = min(max_amount, app.avg_monthly_turnover * 8)
        offers.append({
            "type": "EXPANSION",
            "amount": expansion_amount,
            "tenure_months": 36,
            "rate": base_rate,
            "emi": calculate_emi(expansion_amount, base_rate, 36),
            "purpose": "Business expansion"
        })
        
        # 3. Maximum (longer tenure)
        offers.append({
            "type": "MAXIMUM",
            "amount": max_amount,
            "tenure_months": max(tenure_options),
            "rate": base_rate,
            "emi": calculate_emi(max_amount, base_rate, max(tenure_options)),
            "purpose": "Major capital investment"
        })
        
        return {
            "product": "BUSINESS_LOAN",
            "max_amount": max_amount,
            "max_amount_by_turnover": max_amount_by_turnover,
            "effective_income": effective_income,
            "base_rate": base_rate,
            "offers": offers,
            "tenure_options": tenure_options,
            "processing_fee_pct": self.bl_config.get("processing_fee_pct", 2.5),
            "gst_benefit": app.gst_registered
        }
    
    def negotiate_terms(self, app: BaseLoanApplication, customer_prefs: dict) -> dict:
        """
        Adjust based on FOIR using effective income
        """
        offers = self.compute_initial_offers(app)
        
        preferred_tenure = customer_prefs.get("tenure_months", app.tenure_months)
        preferred_amount = customer_prefs.get("amount", app.amount)
        
        adjusted_amount = min(preferred_amount, offers["max_amount"])
        rate = offers["base_rate"]
        
        # Calculate FOIR using effective income
        emi = calculate_emi(adjusted_amount, rate, preferred_tenure)
        effective_income = offers["effective_income"]
        total_emi = app.applicant.existing_emi + emi
        foir = (total_emi / effective_income) * 100
        
        return {
            "negotiated_amount": round(adjusted_amount, 2),
            "negotiated_tenure": preferred_tenure,
            "rate": rate,
            "emi": emi,
            "foir": round(foir, 2),
            "effective_income": round(effective_income, 2),
            "processing_fee": round(adjusted_amount * (offers["processing_fee_pct"] / 100), 2)
        }
