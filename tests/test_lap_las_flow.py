import pytest
from app.core.orchestrator import Orchestrator

def test_lap_approval():
    orchestrator = Orchestrator()
    
    request = {
        "type": "LOAN_AGAINST_PROPERTY",
        "amount": 2000000,
        "tenure_months": 180,
        "property_value": 4000000,
        "property_city": "Bangalore",
        "property_type": "residential",
        "ltv_requested": 0.50,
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

def test_las_approval():
    orchestrator = Orchestrator()
    
    request = {
        "type": "LOAN_AGAINST_SECURITIES",
        "amount": 500000,
        "tenure_months": 36,
        "portfolio_value": 1200000,
        "securities_type": "MUTUAL_FUNDS",
        "applicant": {
            "customer_id": "CUST001",
            "name": "Rajesh Kumar",
            "age": 32,
            "segment": "SALARIED",
            "monthly_income": 75000,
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

def test_las_bonds():
    orchestrator = Orchestrator()
    
    request = {
        "type": "LOAN_AGAINST_SECURITIES",
        "amount": 700000,
        "tenure_months": 24,
        "portfolio_value": 1000000,
        "securities_type": "BONDS",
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
