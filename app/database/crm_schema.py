"""
NBFC CRM Database Schema - Firebase Collections
Senior Finance Professional Design (15+ years experience)
"""

from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from enum import Enum

class CustomerSegment(Enum):
    PRIME = "PRIME"           # Credit Score 750+, Income 1L+
    PREFERRED = "PREFERRED"   # Credit Score 700-749, Income 50K+
    STANDARD = "STANDARD"     # Credit Score 650-699, Income 25K+
    SUBPRIME = "SUBPRIME"     # Credit Score <650

class LoanStatus(Enum):
    INQUIRY = "INQUIRY"
    APPLICATION = "APPLICATION"
    DOCUMENTATION = "DOCUMENTATION"
    UNDERWRITING = "UNDERWRITING"
    APPROVED = "APPROVED"
    DISBURSED = "DISBURSED"
    ACTIVE = "ACTIVE"
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"

@dataclass
class Customer:
    """Core customer profile - Firebase: customers/{customer_id}"""
    customer_id: str
    name: str
    email: str
    phone: str
    pan: str
    aadhaar: str
    date_of_birth: str
    segment: CustomerSegment
    credit_score: int
    monthly_income: float
    employment_type: str
    employer_name: str
    created_at: datetime
    updated_at: datetime
    kyc_status: str = "PENDING"
    risk_category: str = "MEDIUM"
    lifetime_value: float = 0.0
    total_loans: int = 0
    
    def to_dict(self):
        data = asdict(self)
        data['segment'] = self.segment.value
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        return data

@dataclass
class LoanApplication:
    """Loan applications - Firebase: loan_applications/{application_id}"""
    application_id: str
    customer_id: str
    loan_type: str
    loan_amount: float
    tenure_months: int
    purpose: str
    interest_rate: float
    emi: float
    status: LoanStatus
    created_at: datetime
    updated_at: datetime
    assigned_rm: str = None
    property_value: float = None
    ltv_ratio: float = None
    processing_fee: float = 0.0
    insurance_opted: bool = False
    sip_opted: bool = False
    
    def to_dict(self):
        data = asdict(self)
        data['status'] = self.status.value
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        return data

@dataclass
class CustomerInteraction:
    """All customer touchpoints - Firebase: interactions/{interaction_id}"""
    interaction_id: str
    customer_id: str
    channel: str  # CHAT, CALL, EMAIL, BRANCH, WHATSAPP
    interaction_type: str  # INQUIRY, COMPLAINT, SUPPORT, SALES
    message: str
    agent_id: str
    resolution_status: str
    created_at: datetime
    sentiment_score: float = 0.0  # -1 to 1
    
    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

@dataclass
class DocumentRecord:
    """Document management - Firebase: documents/{document_id}"""
    document_id: str
    customer_id: str
    application_id: str
    document_type: str
    file_name: str
    file_url: str
    verification_status: str
    uploaded_at: datetime
    verified_at: Optional[datetime] = None
    
    def to_dict(self):
        data = asdict(self)
        data['uploaded_at'] = self.uploaded_at.isoformat()
        if self.verified_at:
            data['verified_at'] = self.verified_at.isoformat()
        return data

@dataclass
class PaymentRecord:
    """EMI and payment tracking - Firebase: payments/{payment_id}"""
    payment_id: str
    loan_account_id: str
    customer_id: str
    amount: float
    payment_date: datetime
    due_date: datetime
    status: str  # PAID, PENDING, OVERDUE, BOUNCED
    payment_method: str
    transaction_id: str = None
    penalty: float = 0.0
    
    def to_dict(self):
        data = asdict(self)
        data['payment_date'] = self.payment_date.isoformat()
        data['due_date'] = self.due_date.isoformat()
        return data

# FinTech Integration Collections

@dataclass
class CreditBureauData:
    """Credit bureau integration - Firebase: credit_bureau/{customer_id}"""
    customer_id: str
    bureau_name: str  # CIBIL, EXPERIAN, EQUIFAX
    credit_score: int
    credit_history_length: int
    total_accounts: int
    active_accounts: int
    overdue_accounts: int
    last_updated: datetime
    raw_data: Dict
    
    def to_dict(self):
        data = asdict(self)
        data['last_updated'] = self.last_updated.isoformat()
        return data

@dataclass
class BankStatement:
    """Bank statement analysis - Firebase: bank_statements/{statement_id}"""
    statement_id: str
    customer_id: str
    bank_name: str
    account_number: str
    statement_period: str
    average_balance: float
    salary_credits: List[float]
    bounce_count: int
    analysis_score: float
    uploaded_at: datetime
    
    def to_dict(self):
        data = asdict(self)
        data['uploaded_at'] = self.uploaded_at.isoformat()
        return data

@dataclass
class RiskAssessment:
    """AI-powered risk scoring - Firebase: risk_assessments/{assessment_id}"""
    assessment_id: str
    customer_id: str
    application_id: str
    risk_score: float  # 0-100
    risk_factors: List[str]
    recommendation: str  # APPROVE, REJECT, MANUAL_REVIEW
    confidence_level: float
    created_at: datetime
    model_version: str = "v1.0"
    
    def to_dict(self):
        data = asdict(self)
        data['created_at'] = self.created_at.isoformat()
        return data

# Analytics Collections

@dataclass
class CustomerJourney:
    """Customer journey tracking - Firebase: journeys/{journey_id}"""
    journey_id: str
    customer_id: str
    touchpoints: List[Dict]  # [{step, timestamp, channel, action}]
    conversion_stage: str
    time_to_conversion: int  # minutes
    drop_off_point: str = None
    
    def to_dict(self):
        return asdict(self)

@dataclass
class BusinessMetrics:
    """Daily business metrics - Firebase: metrics/{date}"""
    date: str
    total_applications: int
    approved_applications: int
    disbursed_amount: float
    conversion_rate: float
    average_processing_time: int  # hours
    customer_acquisition_cost: float
    revenue: float
    
    def to_dict(self):
        return asdict(self)

# Firebase Collection Names
COLLECTIONS = {
    'customers': 'customers',
    'loan_applications': 'loan_applications',
    'interactions': 'interactions',
    'documents': 'documents',
    'payments': 'payments',
    'credit_bureau': 'credit_bureau',
    'bank_statements': 'bank_statements',
    'risk_assessments': 'risk_assessments',
    'journeys': 'journeys',
    'metrics': 'metrics'
}