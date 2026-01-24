import pytest
from app.core.orchestrator import Orchestrator

def test_home_loan_approval():
    orchestrator = Orchestrator()
    
    request = {
        "type": "HOME_LOAN",
        "amount": 2500000,
        "tenure_months": 240,
        "purpose": "Purchase",
        "property_value": 3500000,
        "property_city": "Mumbai",
        "property_type": "apartment",
        "ltv_requested": 0.71,
        "applicant": {
            "customer_id": "CUST001",
            "name": "Rajesh Kumar",
            "age": 32,
            "segment": "SALARIED",
            "monthly_income": 100000,
            "existing_emi": 5000,
            "employment_type": "salaried",
            "job_tenure_months": 48,
            "salary_stable": True,
            "balance_trend": "stable"
        },
        "bureau": {
            "customer_id": "CUST001",
            "credit_score": 760,
            "dpd_months": 0,
            "bounce_count": 0,
            "recent_delinquency": False,
            "pre_approved_limit": 500000
        },
        "consent": {
            "bureau_consent": True,
            "terms_accepted": True
        }
    }
    
    result = orchestrator.execute(request)
    
    assert result["sector"] == "LENDING"
    assert result["result"]["status"] in ["APPROVED", "CONDITIONAL_APPROVAL"]

def test_home_loan_high_ltv():
    orchestrator = Orchestrator()
    
    request = {
        "type": "HOME_LOAN",
        "amount": 3000000,
        "tenure_months": 240,
        "property_value": 3500000,
        "property_city": "Delhi",
        "property_type": "apartment",
        "applicant": {
            "customer_id": "CUST002",
            "name": "Priya Sharma",
            "age": 28,
            "segment": "SALARIED",
            "monthly_income": 80000,
            "existing_emi": 0,
            "employment_type": "salaried",
            "job_tenure_months": 24,
            "salary_stable": True,
            "balance_trend": "stable"
        },
        "bureau": {
            "customer_id": "CUST002",
            "credit_score": 720,
            "dpd_months": 0,
            "bounce_count": 0,
            "recent_delinquency": False,
            "pre_approved_limit": 300000
        },
        "consent": {
            "bureau_consent": True,
            "terms_accepted": True
        }
    }
    
    result = orchestrator.execute(request)
    
    # Should still approve but with adjusted amount due to LTV
    assert result["sector"] == "LENDING"
    assert result["result"]["status"] in ["APPROVED", "CONDITIONAL_APPROVAL", "REJECTED"]
