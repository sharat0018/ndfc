import pytest
from app.services.dsa_cross_sell_agent import DSACrossSellAgent
from app.models.cross_sell_models import DsaHandoverRequest

def test_dsa_handover_creation():
    agent = DSACrossSellAgent()
    
    request = DsaHandoverRequest(
        customer_id="CUST001",
        loan_type="PERSONAL_LOAN",
        approved_amount=300000,
        package_id="PKG_WEALTH",
        preferred_contact_time="10:00 AM - 12:00 PM",
        channel="PHONE"
    )
    
    result = agent.create_dsa_handover(request)
    
    assert result.status == "QUEUED"
    assert result.dsa_ticket_id is not None
    assert result.dsa_ticket_id.startswith("DSA")

def test_dsa_handover_different_channels():
    agent = DSACrossSellAgent()
    
    channels = ["BRANCH", "PHONE", "VIDEO_CALL", "FIELD_VISIT"]
    
    for channel in channels:
        request = DsaHandoverRequest(
            customer_id="CUST001",
            loan_type="HOME_LOAN",
            approved_amount=2500000,
            package_id="PKG_PROTECTION",
            channel=channel
        )
        
        result = agent.create_dsa_handover(request)
        
        assert result.status == "QUEUED"
        assert result.dsa_ticket_id is not None
