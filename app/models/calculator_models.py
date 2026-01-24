from typing import Optional, Literal
from pydantic import BaseModel
from app.models.common_models import LoanType

CalculatorType = Literal["EMI", "ELIGIBILITY", "BALANCE_TRANSFER", "TOP_UP", "PMAY", "AREA_CONVERSION", "STAMP_DUTY"]

class CalculatorRequest(BaseModel):
    calculator_type: CalculatorType
    loan_type: Optional[LoanType] = None
    principal: Optional[float] = None
    rate_annual: Optional[float] = None
    tenure_months: Optional[int] = None
    existing_emi: Optional[float] = None
    monthly_income: Optional[float] = None
    property_value: Optional[float] = None
    property_area_value: Optional[float] = None
    property_area_unit: Optional[str] = None
    target_area_unit: Optional[str] = None
    state: Optional[str] = None
    scheme_type: Optional[str] = None
    extra: dict = {}

class CalculatorResponse(BaseModel):
    calculator_type: CalculatorType
    status: Literal["SUCCESS", "ERROR"]
    message: str
    data: dict = {}
