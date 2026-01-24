import pytest
from app.services.verification_agent import VerificationAgent
from app.models.service_models import DocumentUploadRequest

def test_valid_document_upload():
    agent = VerificationAgent()
    
    request = DocumentUploadRequest(
        customer_id="CUST001",
        loan_type="PERSONAL_LOAN",
        document_type="SALARY_SLIP",
        file_name="salary_slip.pdf",
        file_size_kb=500,
        mime_type="application/pdf",
        metadata={}
    )
    
    result = agent.handle_document_upload(request)
    
    assert result.status == "UPLOADED"
    assert result.document_id is not None

def test_invalid_mime_type():
    agent = VerificationAgent()
    
    request = DocumentUploadRequest(
        customer_id="CUST001",
        loan_type="PERSONAL_LOAN",
        document_type="SALARY_SLIP",
        file_name="salary_slip.txt",
        file_size_kb=500,
        mime_type="text/plain",
        metadata={}
    )
    
    result = agent.handle_document_upload(request)
    
    assert result.status == "REJECTED"
    assert "Invalid MIME type" in result.reason

def test_file_too_large():
    agent = VerificationAgent()
    
    request = DocumentUploadRequest(
        customer_id="CUST001",
        loan_type="PERSONAL_LOAN",
        document_type="BANK_STATEMENT",
        file_name="statement.pdf",
        file_size_kb=10000,
        mime_type="application/pdf",
        metadata={}
    )
    
    result = agent.handle_document_upload(request)
    
    assert result.status == "REJECTED"
    assert "too large" in result.reason

def test_file_too_small():
    agent = VerificationAgent()
    
    request = DocumentUploadRequest(
        customer_id="CUST001",
        loan_type="PERSONAL_LOAN",
        document_type="SALARY_SLIP",
        file_name="slip.pdf",
        file_size_kb=5,
        mime_type="application/pdf",
        metadata={}
    )
    
    result = agent.handle_document_upload(request)
    
    assert result.status == "REJECTED"
    assert "too small" in result.reason
