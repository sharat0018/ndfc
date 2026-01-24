from typing import Literal, Optional
from pydantic import BaseModel
from datetime import datetime

SectorType = Literal["LENDING", "WEALTH", "INSURANCE", "SERVICE"]
LoanType = Literal["PERSONAL_LOAN", "HOME_LOAN", "BUSINESS_LOAN", "VEHICLE_LOAN", "LOAN_AGAINST_PROPERTY", "LOAN_AGAINST_SECURITIES"]
Decision = Literal["APPROVE", "CONDITIONAL", "REJECT", "MANUAL_REVIEW"]

class ConsentStatus(BaseModel):
    status: Literal["NOT_ASKED", "PENDING", "GRANTED", "DENIED"]
    timestamp: Optional[datetime] = None
    scope: list[str] = []  # ["KYC_CHECK", "CREDIT_BUREAU_PULL"]
    channel: Optional[str] = None  # "WEB", "APP", "TIA"

class ApplicantProfile(BaseModel):
    customer_id: str
    name: str
    age: int
    segment: Literal["SALARIED", "SELF_EMPLOYED", "NRI"]
    monthly_income: float
    existing_emi: float
    employment_type: Literal["salaried", "self_employed"]
    job_tenure_months: int
    employer_category: Optional[str] = None
    salary_stable: bool = True
    balance_trend: Literal["stable", "declining", "volatile"] = "stable"

class BureauProfile(BaseModel):
    customer_id: str
    credit_score: int
    dpd_months: int
    bounce_count: int
    recent_delinquency: bool
    pre_approved_limit: float

class UnderwritingDecision(BaseModel):
    decision: Decision
    foir: Optional[float] = None
    proposed_emi: Optional[float] = None
    base_rate: float
    rate_min: float
    rate_max: float
    approved_amount: Optional[float] = None
    reason_codes: list[str] = []

class ErrorResponse(BaseModel):
    error_code: str
    message: str
    details: Optional[dict] = None

class AuditEvent(BaseModel):
    event_id: str
    timestamp: datetime
    session_id: str
    customer_id: Optional[str] = None
    event_type: Literal["CONSENT", "KYC_CHECK", "BUREAU_PULL", "UNDERWRITING_DECISION", "PACKAGE_SELECTION", "SANCTION_GENERATED", "DOCUMENT_UPLOAD", "SERVICE_REQUEST", "GRIEVANCE", "ERROR"]
    correlation_id: Optional[str] = None
    payload: dict = {}
