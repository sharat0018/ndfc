import pytest
from app.services.calculator_agent import CalculatorAgent
from app.models.calculator_models import CalculatorRequest

def test_emi_calculator():
    agent = CalculatorAgent()
    
    request = CalculatorRequest(
        calculator_type="EMI",
        principal=300000,
        rate_annual=12.0,
        tenure_months=36
    )
    
    result = agent.execute(request)
    
    assert result.status == "SUCCESS"
    assert result.data["emi"] > 0
    assert result.data["total_interest"] > 0
    assert len(result.data["schedule"]) == 36

def test_eligibility_calculator():
    agent = CalculatorAgent()
    
    request = CalculatorRequest(
        calculator_type="ELIGIBILITY",
        monthly_income=75000,
        existing_emi=5000,
        rate_annual=12.0,
        tenure_months=36
    )
    
    result = agent.execute(request)
    
    assert result.status == "SUCCESS"
    assert result.data["eligible_amount"] > 0
    assert result.data["max_emi"] > 0

def test_balance_transfer_calculator():
    agent = CalculatorAgent()
    
    request = CalculatorRequest(
        calculator_type="BALANCE_TRANSFER",
        principal=500000,
        rate_annual=11.0,
        extra={
            "existing_rate": 14.0,
            "existing_tenure_remaining": 36
        }
    )
    
    result = agent.execute(request)
    
    assert result.status == "SUCCESS"
    assert result.data["monthly_savings"] > 0
    assert result.data["total_savings"] > 0

def test_pmay_calculator():
    agent = CalculatorAgent()
    
    request = CalculatorRequest(
        calculator_type="PMAY",
        principal=800000,
        extra={"income_category": "MIG1"}
    )
    
    result = agent.execute(request)
    
    assert result.status == "SUCCESS"
    assert result.data["indicative_subsidy"] > 0

def test_area_conversion():
    agent = CalculatorAgent()
    
    request = CalculatorRequest(
        calculator_type="AREA_CONVERSION",
        property_area_value=1000,
        property_area_unit="sqft",
        target_area_unit="sqm"
    )
    
    result = agent.execute(request)
    
    assert result.status == "SUCCESS"
    assert result.data["converted_value"] > 0

def test_stamp_duty_calculator():
    agent = CalculatorAgent()
    
    request = CalculatorRequest(
        calculator_type="STAMP_DUTY",
        property_value=5000000,
        state="Maharashtra"
    )
    
    result = agent.execute(request)
    
    assert result.status == "SUCCESS"
    assert result.data["stamp_duty"] > 0
    assert result.data["registration_charges"] > 0
