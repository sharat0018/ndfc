import uuid
from datetime import datetime
from app.models.cross_sell_models import PackageOffer, CrossSellContext, DsaHandoverRequest, DsaHandoverResponse
from app.models.common_models import AuditEvent
from app.services.emi_engine import calculate_emi
from app.core.config_loader import ConfigLoader
from app.core.audit_logger import AuditLogger

class DSACrossSellAgent:
    """
    DSA Cross-Sell Agent - Package recommendations
    
    Role: Generate cross-sell packages WITHOUT influencing approval decision
    Inputs: Application + underwriting decision + cross_sell_rules.json
    Rules: Rate discounts never push below rate_min, no fake profit/tax savings
    Handoff: Packages presented to customer for selection
    """
    
    def __init__(self):
        self.config = ConfigLoader()
        self.cross_sell_rules = self.config.load("cross_sell_rules")
        self.audit_logger = AuditLogger()
    
    def generate_packages(self, context: CrossSellContext) -> list[PackageOffer]:
        """
        Always include:
        - PL_ONLY: rate = base_rate
        - PL_PROTECT: target rate = base_rate - 0.25, but not below rate_min
        - PL_WEALTH: target rate = base_rate - 0.5, but not below rate_min
        
        Cross-sell must NOT influence approval decision.
        """
        packages = []
        base_rate = context.decision.base_rate
        rate_min = context.decision.rate_min
        approved_amount = context.decision.approved_amount or 0
        
        if approved_amount == 0:
            return packages
        
        # Assume 36 months for package comparison
        tenure = 36
        
        # Package 1: Loan Only
        loan_only_emi = calculate_emi(approved_amount, base_rate, tenure)
        loan_only_total = loan_only_emi * tenure
        
        packages.append(PackageOffer(
            id="PKG_LOAN_ONLY",
            name="Loan Only",
            rate=base_rate,
            rate_discount=0.0,
            emi=loan_only_emi,
            total_payable=loan_only_total,
            products=["LOAN_ONLY"],
            description="Standard loan without additional products"
        ))
        
        # Package 2: Protection Bundle (Loan + Credit Protection)
        protection_rules = self.cross_sell_rules.get("packages", {}).get("protection_bundle", {})
        min_income_protection = protection_rules.get("min_income", 25000)
        
        if context.monthly_income >= min_income_protection:
            protection_discount = protection_rules.get("rate_discount", 0.25)
            protection_rate = max(base_rate - protection_discount, rate_min)
            actual_discount = base_rate - protection_rate
            
            protection_emi = calculate_emi(approved_amount, protection_rate, tenure)
            
            # Insurance cost
            insurance_cost_pct = protection_rules.get("insurance_cost_pct", 0.5)
            insurance_cost = approved_amount * (insurance_cost_pct / 100)
            insurance_monthly = insurance_cost / tenure
            
            protection_total_emi = protection_emi + insurance_monthly
            protection_total = protection_total_emi * tenure
            
            # Actual savings (interest savings minus insurance cost)
            interest_savings = (loan_only_emi * tenure) - (protection_emi * tenure)
            net_savings = interest_savings - insurance_cost
            
            packages.append(PackageOffer(
                id="PKG_PROTECTION",
                name="Protection Bundle",
                rate=protection_rate,
                rate_discount=actual_discount,
                emi=round(protection_total_emi, 2),
                total_payable=protection_total,
                savings_vs_base=round(net_savings, 2),
                products=["LOAN", "CREDIT_PROTECTION"],
                description=f"Loan with credit protection insurance - {actual_discount}% rate discount. Total EMI includes ₹{round(insurance_monthly, 2)}/month insurance premium."
            ))
        
        # Package 3: Wealth Bundle (Loan + Investment)
        wealth_rules = self.cross_sell_rules.get("packages", {}).get("wealth_bundle", {})
        min_income_wealth = wealth_rules.get("min_income", 50000)
        
        if context.monthly_income >= min_income_wealth and context.applicant_segment in ["SALARIED", "SELF_EMPLOYED"]:
            wealth_discount = wealth_rules.get("rate_discount", 0.50)
            wealth_rate = max(base_rate - wealth_discount, rate_min)
            actual_discount = base_rate - wealth_rate
            
            wealth_emi = calculate_emi(approved_amount, wealth_rate, tenure)
            sip_amount = wealth_rules.get("min_sip_amount", 2000)
            
            wealth_total_emi = wealth_emi + sip_amount
            wealth_total = wealth_total_emi * tenure
            
            # Interest savings
            interest_savings = (loan_only_emi * tenure) - (wealth_emi * tenure)
            
            packages.append(PackageOffer(
                id="PKG_WEALTH",
                name="Wealth Builder Bundle",
                rate=wealth_rate,
                rate_discount=actual_discount,
                emi=round(wealth_total_emi, 2),
                total_payable=wealth_total,
                savings_vs_base=round(interest_savings, 2),
                products=["LOAN", "MUTUAL_FUND_SIP"],
                description=f"Loan with SIP investment - {actual_discount}% rate discount + wealth creation. Total EMI includes ₹{sip_amount}/month SIP."
            ))
        
        return packages
    
    def recommend_package(self, context: CrossSellContext) -> PackageOffer:
        """
        Recommend package based on income and profile
        """
        packages = self.generate_packages(context)
        
        if not packages:
            return None
        
        # Default to loan only
        if len(packages) == 1:
            return packages[0]
        
        # Recommend based on income and profile
        if context.monthly_income >= 50000 and len(packages) > 2:
            return packages[2]  # Wealth bundle
        elif context.monthly_income >= 25000 and len(packages) > 1:
            return packages[1]  # Protection bundle
        else:
            return packages[0]  # Loan only
    
    def create_dsa_handover(self, req: DsaHandoverRequest) -> DsaHandoverResponse:
        dsa_ticket_id = f"DSA{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
        
        event = AuditEvent(
            event_id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            session_id="DSA_HANDOVER",
            customer_id=req.customer_id,
            event_type="SERVICE_REQUEST",
            payload={
                "dsa_ticket_id": dsa_ticket_id,
                "loan_type": req.loan_type,
                "approved_amount": req.approved_amount,
                "package_id": req.package_id,
                "channel": req.channel,
                "preferred_contact_time": req.preferred_contact_time
            }
        )
        
        self.audit_logger.log_event(event)
        
        return DsaHandoverResponse(
            status="QUEUED",
            dsa_ticket_id=dsa_ticket_id
        )
