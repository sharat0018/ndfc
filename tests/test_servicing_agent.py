import pytest
from app.services.servicing_agent import ServicingAgent
from app.models.service_models import ServiceIntent

def test_check_eligibility():
    agent = ServicingAgent()
    
    intent = ServiceIntent(
        intent_type="CHECK_ELIGIBILITY",
        sector="LENDING",
        params={
            "monthly_income": 75000,
            "existing_emi": 5000,
            "rate_annual": 12.0,
            "tenure_months": 36
        }
    )
    
    result = agent.handle_service_request(intent)
    
    assert result.status == "SUCCESS"
    assert "eligible_amount" in result.data

def test_calculate_emi():
    agent = ServicingAgent()
    
    intent = ServiceIntent(
        intent_type="CALCULATE_EMI",
        sector="LENDING",
        params={
            "principal": 300000,
            "rate_annual": 12.0,
            "tenure_months": 36
        }
    )
    
    result = agent.handle_service_request(intent)
    
    assert result.status == "SUCCESS"
    assert "emi" in result.data

def test_loan_status():
    agent = ServicingAgent()
    
    intent = ServiceIntent(
        intent_type="LOAN_STATUS",
        sector="LENDING",
        loan_id="LOAN001"
    )
    
    result = agent.handle_service_request(intent)
    
    assert result.status == "SUCCESS"
    assert "outstanding_principal" in result.data

def test_repayment_schedule():
    agent = ServicingAgent()
    
    intent = ServiceIntent(
        intent_type="REPAYMENT_SCHEDULE",
        sector="LENDING",
        loan_id="LOAN001"
    )
    
    result = agent.handle_service_request(intent)
    
    assert result.status == "SUCCESS"
    assert "schedule" in result.data

def test_foreclosure_quote():
    agent = ServicingAgent()
    
    intent = ServiceIntent(
        intent_type="FORECLOSURE_QUOTE",
        sector="LENDING",
        loan_id="LOAN001"
    )
    
    result = agent.handle_service_request(intent)
    
    assert result.status == "SUCCESS"
    assert "total_foreclosure_amount" in result.data

def test_raise_grievance():
    agent = ServicingAgent()
    
    intent = ServiceIntent(
        intent_type="RAISE_GRIEVANCE",
        sector="SERVICE",
        customer_id="CUST001",
        params={
            "issue_type": "EMI_DEDUCTION_ISSUE",
            "description": "EMI deducted twice",
            "timestamp": "20240101120000"
        }
    )
    
    result = agent.handle_service_request(intent)
    
    assert result.status == "SUCCESS"
    assert "grievance_id" in result.data
