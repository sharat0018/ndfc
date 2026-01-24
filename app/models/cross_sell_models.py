from typing import Optional, Literal
from pydantic import BaseModel
from app.models.common_models import LoanType, UnderwritingDecision

class PackageOffer(BaseModel):
    id: str
    name: str
    rate: float
    rate_discount: float
    emi: float
    total_payable: float
    savings_vs_base: Optional[float] = None
    products: list[str]
    description: str

class CrossSellContext(BaseModel):
    loan_type: LoanType
    decision: UnderwritingDecision
    applicant_segment: str
    monthly_income: float

class DsaHandoverRequest(BaseModel):
    customer_id: str
    loan_type: LoanType
    approved_amount: float
    package_id: str
    preferred_contact_time: Optional[str] = None
    channel: Literal["BRANCH", "PHONE", "VIDEO_CALL", "FIELD_VISIT"]

class DsaHandoverResponse(BaseModel):
    status: Literal["QUEUED", "FAILED"]
    dsa_ticket_id: Optional[str] = None
