from typing import Optional, Literal
from pydantic import BaseModel
from app.models.common_models import LoanType, ApplicantProfile, BureauProfile

class BaseLoanApplication(BaseModel):
    loan_type: LoanType
    amount: float
    tenure_months: int
    purpose: Optional[str] = None
    applicant: ApplicantProfile
    bureau: BureauProfile

class PersonalLoanApplication(BaseLoanApplication):
    loan_type: LoanType = "PERSONAL_LOAN"
    channel: Literal["WEB", "APP", "TIA", "API"] = "WEB"
    hybrid_term_flag: bool = False

class HomeLoanApplication(BaseLoanApplication):
    loan_type: LoanType = "HOME_LOAN"
    property_value: float
    property_city: str
    property_type: str
    ltv_requested: Optional[float] = None

class BusinessLoanApplication(BaseLoanApplication):
    loan_type: LoanType = "BUSINESS_LOAN"
    business_vintage_months: int
    avg_monthly_turnover: float
    gst_registered: bool
    cash_heavy_business: bool = False

class VehicleLoanApplication(BaseLoanApplication):
    loan_type: LoanType = "VEHICLE_LOAN"
    vehicle_type: Literal["USED_CAR", "TWO_WHEELER"]
    asset_value: float
    down_payment: float

class LAPApplication(BaseLoanApplication):
    loan_type: LoanType = "LOAN_AGAINST_PROPERTY"
    property_value: float
    property_city: str
    property_type: str
    ltv_requested: Optional[float] = None

class LASApplication(BaseLoanApplication):
    loan_type: LoanType = "LOAN_AGAINST_SECURITIES"
    portfolio_value: float
    securities_type: Literal["MUTUAL_FUNDS", "SHARES", "BONDS"]
