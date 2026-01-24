import pytest
from app.core.orchestrator import Orchestrator

def test_vehicle_loan_used_car():
    orchestrator = Orchestrator()
    
    request = {
        "type": "VEHICLE_LOAN",
        "amount": 400000,
        "tenure_months": 48,
        "vehicle_type": "USED_CAR",
        "asset_value": 500000,
        "down_payment": 100000,
        "applicant": {
            "customer_id": "CUST002",
            "name": "Priya Sharma",
            "age": 28,
            "segment": "SALARIED",
            "monthly_income": 50000,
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
    
    assert result["sector"] == "LENDING"
    assert result["result"]["status"] in ["APPROVED", "CONDITIONAL_APPROVAL"]

def test_vehicle_loan_two_wheeler():
    orchestrator = Orchestrator()
    
    request = {
        "type": "VEHICLE_LOAN",
        "amount": 80000,
        "tenure_months": 36,
        "vehicle_type": "TWO_WHEELER",
        "asset_value": 100000,
        "down_payment": 20000,
        "applicant": {
            "customer_id": "CUST996",
            "name": "Young Professional",
            "age": 25,
            "segment": "SALARIED",
            "monthly_income": 35000,
            "existing_emi": 0,
            "employment_type": "salaried",
            "job_tenure_months": 12,
            "salary_stable": True,
            "balance_trend": "stable"
        },
        "bureau": {
            "customer_id": "CUST996",
            "credit_score": 710,
            "dpd_months": 0,
            "bounce_count": 0,
            "recent_delinquency": False,
            "pre_approved_limit": 100000
        },
        "consent": {
            "bureau_consent": True,
            "terms_accepted": True
        }
    }
    
    result = orchestrator.execute(request)
    
    assert result["sector"] == "LENDING"
    assert result["result"]["status"] in ["APPROVED", "CONDITIONAL_APPROVAL", "PENDING_KYC"]
