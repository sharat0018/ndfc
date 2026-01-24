import pytest
import uuid
from datetime import datetime
from pathlib import Path
from app.core.audit_logger import AuditLogger
from app.models.common_models import AuditEvent

def test_audit_event_logging():
    logger = AuditLogger("logs/test_audit.log")
    
    event = AuditEvent(
        event_id=str(uuid.uuid4()),
        timestamp=datetime.now(),
        session_id="TEST_SESSION",
        customer_id="CUST001",
        event_type="CONSENT",
        payload={"status": "GRANTED"}
    )
    
    logger.log_event(event)
    
    log_file = Path("logs/test_audit.log")
    assert log_file.exists()

def test_pii_masking_in_audit():
    logger = AuditLogger("logs/test_audit_pii.log")
    
    event = AuditEvent(
        event_id=str(uuid.uuid4()),
        timestamp=datetime.now(),
        session_id="TEST_SESSION",
        customer_id="CUST001",
        event_type="KYC_CHECK",
        payload={
            "pan": "ABCDE1234F",
            "aadhaar": "1234 5678 9012"
        }
    )
    
    logger.log_event(event)
    
    log_file = Path("logs/test_audit_pii.log")
    assert log_file.exists()
    
    with open(log_file) as f:
        content = f.read()
        assert "ABCDEXXXXF" in content
        assert "XXXX-XXXX-9012" in content
        assert "ABCDE1234F" not in content

def test_all_event_types():
    logger = AuditLogger("logs/test_audit_types.log")
    
    event_types = ["CONSENT", "KYC_CHECK", "BUREAU_PULL", "UNDERWRITING_DECISION", 
                   "PACKAGE_SELECTION", "SANCTION_GENERATED", "DOCUMENT_UPLOAD", 
                   "SERVICE_REQUEST", "GRIEVANCE", "ERROR"]
    
    for event_type in event_types:
        event = AuditEvent(
            event_id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            session_id="TEST_SESSION",
            customer_id="CUST001",
            event_type=event_type,
            payload={"test": "data"}
        )
        
        logger.log_event(event)
    
    log_file = Path("logs/test_audit_types.log")
    assert log_file.exists()
