import pytest
from app.core.orchestrator import Orchestrator

def test_personal_loan_approval():
    orchestrator = Orchestrator()
    
    request = {
        "type": "PERSONAL_LOAN",
        "amount": 300000,
        "tenure_months": 36,
        "purpose": "Home renovation",
        "applicant": {
            "customer_id": "CUST001",
            "name": "Rajesh Kumar",
            "age": 32,
            "segment": "SALARIED",
            "monthly_income": 75000,
            "existing_emi": 5000,
            "employment_type": "salaried",
            "job_tenure_months": 48,
            "employer_category": "Category A",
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
    assert "decision" in result["result"]
    assert "sanction_letter" in result["result"]
    assert "cross_sell_packages" in result["result"]

def test_personal_loan_rejection_low_score():
    orchestrator = Orchestrator()
    
    request = {
        "type": "PERSONAL_LOAN",
        "amount": 300000,
        "tenure_months": 36,
        "applicant": {
            "customer_id": "CUST999",
            "name": "Test User",
            "age": 30,
            "segment": "SALARIED",
            "monthly_income": 50000,
            "existing_emi": 0,
            "employment_type": "salaried",
            "job_tenure_months": 24,
            "salary_stable": True,
            "balance_trend": "stable"
        },
        "bureau": {
            "customer_id": "CUST999",
            "credit_score": 650,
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
    
    assert result["result"]["status"] == "REJECTED"
    assert "LOW_SCORE" in result["result"]["decision"]["reason_codes"]

def test_personal_loan_high_foir():
    orchestrator = Orchestrator()
    
    request = {
        "type": "PERSONAL_LOAN",
        "amount": 500000,
        "tenure_months": 24,
        "applicant": {
            "customer_id": "CUST998",
            "name": "Test User 2",
            "age": 35,
            "segment": "SALARIED",
            "monthly_income": 50000,
            "existing_emi": 20000,
            "employment_type": "salaried",
            "job_tenure_months": 36,
            "salary_stable": True,
            "balance_trend": "stable"
        },
        "bureau": {
            "customer_id": "CUST998",
            "credit_score": 750,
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
    
    assert result["result"]["status"] == "REJECTED"
    assert "FOIR_TOO_HIGH" in result["result"]["decision"]["reason_codes"]
