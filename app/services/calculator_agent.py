from app.models.calculator_models import CalculatorRequest, CalculatorResponse
from app.services.emi_engine import calculate_emi, generate_schedule
import json
from pathlib import Path

class CalculatorAgent:
    def __init__(self):
        self.load_configs()
    
    def load_configs(self):
        config_dir = Path(__file__).parent.parent / "config"
        
        pmay_path = config_dir / "pmay_config.json"
        self.pmay_config = json.load(open(pmay_path)) if pmay_path.exists() else {}
        
        area_path = config_dir / "area_config.json"
        self.area_config = json.load(open(area_path)) if area_path.exists() else {}
        
        stamp_path = config_dir / "stamp_duty_config.json"
        self.stamp_config = json.load(open(stamp_path)) if stamp_path.exists() else {}
    
    def execute(self, request: CalculatorRequest) -> CalculatorResponse:
        if request.calculator_type == "EMI":
            return self._calculate_emi(request)
        elif request.calculator_type == "ELIGIBILITY":
            return self._calculate_eligibility(request)
        elif request.calculator_type == "BALANCE_TRANSFER":
            return self._calculate_balance_transfer(request)
        elif request.calculator_type == "TOP_UP":
            return self._calculate_top_up(request)
        elif request.calculator_type == "PMAY":
            return self._calculate_pmay(request)
        elif request.calculator_type == "AREA_CONVERSION":
            return self._convert_area(request)
        elif request.calculator_type == "STAMP_DUTY":
            return self._calculate_stamp_duty(request)
        
        return CalculatorResponse(
            calculator_type=request.calculator_type,
            status="ERROR",
            message="Unknown calculator type"
        )
    
    def _calculate_emi(self, req: CalculatorRequest) -> CalculatorResponse:
        if not all([req.principal, req.rate_annual, req.tenure_months]):
            return CalculatorResponse(
                calculator_type="EMI",
                status="ERROR",
                message="Missing required parameters"
            )
        
        emi = calculate_emi(req.principal, req.rate_annual, req.tenure_months)
        total_payable = emi * req.tenure_months
        total_interest = total_payable - req.principal
        
        return CalculatorResponse(
            calculator_type="EMI",
            status="SUCCESS",
            message="EMI calculated successfully",
            data={
                "emi": emi,
                "principal": req.principal,
                "total_interest": round(total_interest, 2),
                "total_payable": round(total_payable, 2),
                "schedule": generate_schedule(req.principal, req.rate_annual, req.tenure_months)
            }
        )
    
    def _calculate_eligibility(self, req: CalculatorRequest) -> CalculatorResponse:
        if not all([req.monthly_income, req.rate_annual, req.tenure_months]):
            return CalculatorResponse(
                calculator_type="ELIGIBILITY",
                status="ERROR",
                message="Missing required parameters"
            )
        
        existing_emi = req.existing_emi or 0
        max_emi = (req.monthly_income * 0.40) - existing_emi
        
        if max_emi <= 0:
            return CalculatorResponse(
                calculator_type="ELIGIBILITY",
                status="SUCCESS",
                message="No eligibility due to high existing obligations",
                data={"eligible_amount": 0, "max_emi": 0}
            )
        
        r = req.rate_annual / (12 * 100)
        eligible_amount = max_emi * (pow(1 + r, req.tenure_months) - 1) / (r * pow(1 + r, req.tenure_months))
        
        return CalculatorResponse(
            calculator_type="ELIGIBILITY",
            status="SUCCESS",
            message="Eligibility calculated",
            data={
                "eligible_amount": round(eligible_amount, 2),
                "max_emi": round(max_emi, 2),
                "monthly_income": req.monthly_income,
                "existing_emi": existing_emi
            }
        )
    
    def _calculate_balance_transfer(self, req: CalculatorRequest) -> CalculatorResponse:
        existing_rate = req.extra.get("existing_rate", 14.0)
        existing_tenure = req.extra.get("existing_tenure_remaining", 36)
        outstanding = req.principal or 0
        
        existing_emi = calculate_emi(outstanding, existing_rate, existing_tenure)
        new_emi = calculate_emi(outstanding, req.rate_annual or 11.0, existing_tenure)
        
        monthly_savings = existing_emi - new_emi
        total_savings = monthly_savings * existing_tenure
        
        return CalculatorResponse(
            calculator_type="BALANCE_TRANSFER",
            status="SUCCESS",
            message="Balance transfer savings calculated",
            data={
                "existing_emi": existing_emi,
                "new_emi": new_emi,
                "monthly_savings": round(monthly_savings, 2),
                "total_savings": round(total_savings, 2),
                "processing_fee": outstanding * 0.02
            }
        )
    
    def _calculate_top_up(self, req: CalculatorRequest) -> CalculatorResponse:
        existing_loan = req.extra.get("existing_loan_amount", 0)
        top_up_amount = req.principal or 0
        total_amount = existing_loan + top_up_amount
        
        new_emi = calculate_emi(total_amount, req.rate_annual or 12.0, req.tenure_months or 36)
        
        return CalculatorResponse(
            calculator_type="TOP_UP",
            status="SUCCESS",
            message="Top-up calculated",
            data={
                "existing_loan": existing_loan,
                "top_up_amount": top_up_amount,
                "total_loan": total_amount,
                "new_emi": new_emi
            }
        )
    
    def _calculate_pmay(self, req: CalculatorRequest) -> CalculatorResponse:
        income_category = req.extra.get("income_category", "MIG1")
        loan_amount = req.principal or 0
        
        subsidy_rates = self.pmay_config.get("subsidy_rates", {
            "EWS_LIG": 6.5,
            "MIG1": 4.0,
            "MIG2": 3.0
        })
        
        max_loan_eligible = self.pmay_config.get("max_loan_eligible", {
            "EWS_LIG": 600000,
            "MIG1": 900000,
            "MIG2": 1200000
        })
        
        subsidy_rate = subsidy_rates.get(income_category, 0)
        max_loan = max_loan_eligible.get(income_category, 0)
        eligible_loan = min(loan_amount, max_loan)
        
        # NPV calculation for subsidy
        tenure_years = 20
        subsidy_amount = eligible_loan * subsidy_rate / 100 * tenure_years * 0.3
        
        return CalculatorResponse(
            calculator_type="PMAY",
            status="SUCCESS",
            message="PMAY subsidy calculated",
            data={
                "income_category": income_category,
                "loan_amount": loan_amount,
                "eligible_loan_amount": eligible_loan,
                "subsidy_rate": subsidy_rate,
                "indicative_subsidy": round(subsidy_amount, 2)
            }
        )
    
    def _convert_area(self, req: CalculatorRequest) -> CalculatorResponse:
        if not all([req.property_area_value, req.property_area_unit, req.target_area_unit]):
            return CalculatorResponse(
                calculator_type="AREA_CONVERSION",
                status="ERROR",
                message="Missing area parameters"
            )
        
        conversions = self.area_config.get("conversions", {
            "sqft_to_sqm": 0.092903,
            "sqft_to_sqyd": 0.111111,
            "sqft_to_acre": 0.000022957,
            "sqm_to_sqft": 10.7639,
            "sqyd_to_sqft": 9.0,
            "acre_to_sqft": 43560
        })
        
        key = f"{req.property_area_unit}_to_{req.target_area_unit}"
        factor = conversions.get(key, 1.0)
        converted_value = req.property_area_value * factor
        
        return CalculatorResponse(
            calculator_type="AREA_CONVERSION",
            status="SUCCESS",
            message="Area converted",
            data={
                "original_value": req.property_area_value,
                "original_unit": req.property_area_unit,
                "converted_value": round(converted_value, 2),
                "target_unit": req.target_area_unit
            }
        )
    
    def _calculate_stamp_duty(self, req: CalculatorRequest) -> CalculatorResponse:
        if not all([req.property_value, req.state]):
            return CalculatorResponse(
                calculator_type="STAMP_DUTY",
                status="ERROR",
                message="Missing property value or state"
            )
        
        state_rates = self.stamp_config.get("state_rates", {
            "Maharashtra": {"stamp_duty": 5.0, "registration": 1.0},
            "Karnataka": {"stamp_duty": 5.0, "registration": 1.0},
            "Delhi": {"stamp_duty": 6.0, "registration": 1.0},
            "Tamil Nadu": {"stamp_duty": 7.0, "registration": 1.0}
        })
        
        rates = state_rates.get(req.state, {"stamp_duty": 5.0, "registration": 1.0})
        stamp_duty = req.property_value * rates["stamp_duty"] / 100
        registration = req.property_value * rates["registration"] / 100
        
        return CalculatorResponse(
            calculator_type="STAMP_DUTY",
            status="SUCCESS",
            message="Stamp duty calculated",
            data={
                "property_value": req.property_value,
                "state": req.state,
                "stamp_duty": round(stamp_duty, 2),
                "registration_charges": round(registration, 2),
                "total": round(stamp_duty + registration, 2)
            }
        )
