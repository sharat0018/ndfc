import pytest
from app.core.orchestrator import Orchestrator

def test_business_loan_approval():
    orchestrator = Orchestrator()
    
    request = {
        "type": "BUSINESS_LOAN",
        "amount": 500000,
        "tenure_months": 36,
        "purpose": "Working capital",
        "business_vintage_months": 36,
        "avg_monthly_turnover": 200000,
        "gst_registered": True,
        "cash_heavy_business": False,
        "applicant": {
            "customer_id": "CUST003",
            "name": "Amit Patel",
            "age": 40,
            "segment": "SELF_EMPLOYED",
            "monthly_income": 120000,
            "existing_emi": 15000,
            "employment_type": "self_employed",
            "job_tenure_months": 60,
            "salary_stable": True,
            "balance_trend": "stable"
        },
        "bureau": {
            "customer_id": "CUST003",
            "credit_score": 780,
            "dpd_months": 0,
            "bounce_count": 0,
            "recent_delinquency": False,
            "pre_approved_limit": 1000000
        },
        "consent": {
            "bureau_consent": True,
            "terms_accepted": True
        }
    }
    
    result = orchestrator.execute(request)
    
    assert result["sector"] == "LENDING"
    assert result["result"]["status"] in ["APPROVED", "CONDITIONAL_APPROVAL"]

def test_business_loan_new_business():
    orchestrator = Orchestrator()
    
    request = {
        "type": "BUSINESS_LOAN",
        "amount": 300000,
        "tenure_months": 24,
        "business_vintage_months": 8,
        "avg_monthly_turnover": 100000,
        "gst_registered": False,
        "cash_heavy_business": False,
        "applicant": {
            "customer_id": "CUST997",
            "name": "New Business Owner",
            "age": 35,
            "segment": "SELF_EMPLOYED",
            "monthly_income": 60000,
            "existing_emi": 0,
            "employment_type": "self_employed",
            "job_tenure_months": 8,
            "salary_stable": True,
            "balance_trend": "stable"
        },
        "bureau": {
            "customer_id": "CUST997",
            "credit_score": 720,
            "dpd_months": 0,
            "bounce_count": 0,
            "recent_delinquency": False,
            "pre_approved_limit": 0
        },
        "consent": {
            "bureau_consent": True,
            "terms_accepted": True
        }
    }
    
    result = orchestrator.execute(request)
    
    # Should go to manual review due to new business or pending KYC
    assert result["result"]["status"] in ["MANUAL_REVIEW", "CONDITIONAL_APPROVAL", "PENDING_KYC"]
