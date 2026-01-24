import pytest
from datetime import datetime
from app.core.session_service import SessionService
from app.models.common_models import ConsentStatus
from app.core.orchestrator import Orchestrator

def test_consent_not_asked():
    session_service = SessionService()
    consent = session_service.get_consent("TEST_SESSION", "CUST001")
    
    assert consent.status == "NOT_ASKED"

def test_consent_granted():
    session_service = SessionService()
    
    consent = ConsentStatus(
        status="GRANTED",
        timestamp=datetime.now(),
        scope=["KYC_CHECK", "CREDIT_BUREAU_PULL"],
        channel="WEB"
    )
    
    session_service.set_consent("TEST_SESSION", "CUST001", consent)
    
    retrieved = session_service.get_consent("TEST_SESSION", "CUST001")
    assert retrieved.status == "GRANTED"
    assert "KYC_CHECK" in retrieved.scope

def test_consent_denied():
    session_service = SessionService()
    
    consent = ConsentStatus(
        status="DENIED",
        timestamp=datetime.now(),
        scope=[],
        channel="APP"
    )
    
    session_service.set_consent("TEST_SESSION", "CUST002", consent)
    
    retrieved = session_service.get_consent("TEST_SESSION", "CUST002")
    assert retrieved.status == "DENIED"

def test_underwriting_without_consent():
    orchestrator = Orchestrator()
    
    request = {
        "type": "PERSONAL_LOAN",
        "amount": 300000,
        "tenure_months": 36,
        "session_id": "NO_CONSENT_SESSION",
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
            "credit_score": 750,
            "dpd_months": 0,
            "bounce_count": 0,
            "recent_delinquency": False,
            "pre_approved_limit": 0
        }
    }
    
    result = orchestrator.execute(request)
    
    assert result["result"]["status"] == "CONSENT_REQUIRED"
    assert "required_scope" in result["result"]
