from typing import Optional, Literal
from pydantic import BaseModel
from app.models.common_models import SectorType, LoanType

class ServiceIntent(BaseModel):
    intent_type: Literal["CHECK_ELIGIBILITY", "CALCULATE_EMI", "LOAN_STATUS", "DOWNLOAD_STATEMENT", "REPAYMENT_SCHEDULE", "FORECLOSURE_QUOTE", "RAISE_GRIEVANCE"]
    sector: SectorType
    loan_type: Optional[LoanType] = None
    customer_id: Optional[str] = None
    loan_id: Optional[str] = None
    params: dict = {}

class ServiceResponse(BaseModel):
    status: Literal["SUCCESS", "ERROR"]
    message: str
    data: Optional[dict] = None

class DocumentUploadRequest(BaseModel):
    customer_id: str
    loan_type: LoanType
    document_type: Literal["SALARY_SLIP", "BANK_STATEMENT", "PROPERTY_DOC", "BUSINESS_DOC"]
    file_name: str
    file_size_kb: int
    mime_type: str
    metadata: dict = {}

class DocumentUploadResponse(BaseModel):
    status: Literal["UPLOADED", "REJECTED"]
    reason: Optional[str] = None
    document_id: Optional[str] = None
