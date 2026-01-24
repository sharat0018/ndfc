import pytest
from app.core.orchestrator import Orchestrator

def test_orchestrator_lending_routing():
    orchestrator = Orchestrator()
    
    request = {
        "type": "PERSONAL_LOAN",
        "amount": 300000,
        "tenure_months": 36,
        "applicant": {
            "customer_id": "CUST001",
            "name": "Test User",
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
        }
    }
    
    result = orchestrator.execute(request)
    
    assert "session_id" in result
    assert result["sector"] == "LENDING"
    assert "result" in result

def test_orchestrator_service_routing():
    orchestrator = Orchestrator()
    
    request = {
        "type": "SERVICE",
        "intent_type": "LOAN_STATUS",
        "sector": "LENDING",
        "loan_id": "LOAN001"
    }
    
    result = orchestrator.execute(request)
    
    assert "session_id" in result
    assert result["sector"] == "SERVICE"
    assert "result" in result

def test_orchestrator_session_management():
    orchestrator = Orchestrator()
    
    request = {
        "type": "PERSONAL_LOAN",
        "session_id": "TEST_SESSION_001",
        "amount": 200000,
        "tenure_months": 24,
        "applicant": {
            "customer_id": "CUST002",
            "name": "Test User",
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
        }
    }
    
    result = orchestrator.execute(request)
    
    assert result["session_id"] == "TEST_SESSION_001"
