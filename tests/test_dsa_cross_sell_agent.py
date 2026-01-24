import pytest
from app.services.dsa_cross_sell_agent import DSACrossSellAgent
from app.models.cross_sell_models import CrossSellContext
from app.models.common_models import UnderwritingDecision

def test_generate_packages_basic():
    agent = DSACrossSellAgent()
    
    decision = UnderwritingDecision(
        decision="APPROVE",
        foir=35.0,
        proposed_emi=8500.0,
        base_rate=12.0,
        rate_min=11.5,
        rate_max=13.5,
        approved_amount=300000,
        reason_codes=["FOIR_OK"]
    )
    
    context = CrossSellContext(
        loan_type="PERSONAL_LOAN",
        decision=decision,
        applicant_segment="SALARIED",
        monthly_income=75000
    )
    
    packages = agent.generate_packages(context)
    
    assert len(packages) >= 1
    assert packages[0].name == "Loan Only"

def test_generate_packages_with_protection():
    agent = DSACrossSellAgent()
    
    decision = UnderwritingDecision(
        decision="APPROVE",
        foir=35.0,
        proposed_emi=8500.0,
        base_rate=12.0,
        rate_min=11.5,
        rate_max=13.5,
        approved_amount=300000,
        reason_codes=["FOIR_OK"]
    )
    
    context = CrossSellContext(
        loan_type="PERSONAL_LOAN",
        decision=decision,
        applicant_segment="SALARIED",
        monthly_income=30000
    )
    
    packages = agent.generate_packages(context)
    
    assert len(packages) >= 2
    protection_pkg = [p for p in packages if "Protection" in p.name]
    assert len(protection_pkg) > 0
    assert protection_pkg[0].rate_discount == 0.25

def test_generate_packages_with_wealth():
    agent = DSACrossSellAgent()
    
    decision = UnderwritingDecision(
        decision="APPROVE",
        foir=30.0,
        proposed_emi=15000.0,
        base_rate=12.0,
        rate_min=11.5,
        rate_max=13.5,
        approved_amount=500000,
        reason_codes=["FOIR_OK"]
    )
    
    context = CrossSellContext(
        loan_type="PERSONAL_LOAN",
        decision=decision,
        applicant_segment="SALARIED",
        monthly_income=60000
    )
    
    packages = agent.generate_packages(context)
    
    assert len(packages) == 3
    wealth_pkg = [p for p in packages if "Wealth" in p.name]
    assert len(wealth_pkg) > 0
    assert wealth_pkg[0].rate_discount == 0.50

def test_recommend_package():
    agent = DSACrossSellAgent()
    
    decision = UnderwritingDecision(
        decision="APPROVE",
        foir=30.0,
        proposed_emi=15000.0,
        base_rate=12.0,
        rate_min=11.5,
        rate_max=13.5,
        approved_amount=500000,
        reason_codes=["FOIR_OK"]
    )
    
    context = CrossSellContext(
        loan_type="PERSONAL_LOAN",
        decision=decision,
        applicant_segment="SALARIED",
        monthly_income=60000
    )
    
    recommended = agent.recommend_package(context)
    
    assert recommended is not None
    assert "Wealth" in recommended.name
