from app.models.service_models import ServiceIntent, ServiceResponse
from app.services.statement_service import generate_statement, get_repayment_schedule, calculate_foreclosure
from app.services.calculator_agent import CalculatorAgent
from app.models.calculator_models import CalculatorRequest

class ServicingAgent:
    def __init__(self):
        self.calculator = CalculatorAgent()
    
    def handle_service_request(self, intent: ServiceIntent) -> ServiceResponse:
        if intent.intent_type == "CHECK_ELIGIBILITY":
            return self._handle_eligibility(intent)
        elif intent.intent_type == "CALCULATE_EMI":
            return self._handle_emi_calculation(intent)
        elif intent.intent_type == "LOAN_STATUS":
            return self._handle_loan_status(intent)
        elif intent.intent_type == "DOWNLOAD_STATEMENT":
            return self._handle_statement(intent)
        elif intent.intent_type == "REPAYMENT_SCHEDULE":
            return self._handle_schedule(intent)
        elif intent.intent_type == "FORECLOSURE_QUOTE":
            return self._handle_foreclosure(intent)
        elif intent.intent_type == "RAISE_GRIEVANCE":
            return self._handle_grievance(intent)
        
        return ServiceResponse(
            status="ERROR",
            message="Unknown service intent"
        )
    
    def _handle_eligibility(self, intent: ServiceIntent) -> ServiceResponse:
        calc_req = CalculatorRequest(
            calculator_type="ELIGIBILITY",
            monthly_income=intent.params.get("monthly_income"),
            existing_emi=intent.params.get("existing_emi", 0),
            rate_annual=intent.params.get("rate_annual", 12.0),
            tenure_months=intent.params.get("tenure_months", 36)
        )
        
        result = self.calculator.execute(calc_req)
        
        return ServiceResponse(
            status="SUCCESS",
            message="Eligibility calculated",
            data=result.data
        )
    
    def _handle_emi_calculation(self, intent: ServiceIntent) -> ServiceResponse:
        calc_req = CalculatorRequest(
            calculator_type="EMI",
            principal=intent.params.get("principal"),
            rate_annual=intent.params.get("rate_annual"),
            tenure_months=intent.params.get("tenure_months")
        )
        
        result = self.calculator.execute(calc_req)
        
        return ServiceResponse(
            status="SUCCESS",
            message="EMI calculated",
            data=result.data
        )
    
    def _handle_loan_status(self, intent: ServiceIntent) -> ServiceResponse:
        if not intent.loan_id:
            return ServiceResponse(status="ERROR", message="Loan ID required")
        
        statement = generate_statement(intent.loan_id)
        
        if "error" in statement:
            return ServiceResponse(status="ERROR", message=statement["error"])
        
        return ServiceResponse(
            status="SUCCESS",
            message="Loan status retrieved",
            data=statement
        )
    
    def _handle_statement(self, intent: ServiceIntent) -> ServiceResponse:
        if not intent.loan_id:
            return ServiceResponse(status="ERROR", message="Loan ID required")
        
        statement = generate_statement(intent.loan_id)
        
        if "error" in statement:
            return ServiceResponse(status="ERROR", message=statement["error"])
        
        return ServiceResponse(
            status="SUCCESS",
            message="Statement generated",
            data=statement
        )
    
    def _handle_schedule(self, intent: ServiceIntent) -> ServiceResponse:
        if not intent.loan_id:
            return ServiceResponse(status="ERROR", message="Loan ID required")
        
        schedule = get_repayment_schedule(intent.loan_id)
        
        return ServiceResponse(
            status="SUCCESS",
            message="Repayment schedule generated",
            data={"schedule": schedule}
        )
    
    def _handle_foreclosure(self, intent: ServiceIntent) -> ServiceResponse:
        if not intent.loan_id:
            return ServiceResponse(status="ERROR", message="Loan ID required")
        
        foreclosure = calculate_foreclosure(intent.loan_id)
        
        if "error" in foreclosure:
            return ServiceResponse(status="ERROR", message=foreclosure["error"])
        
        return ServiceResponse(
            status="SUCCESS",
            message="Foreclosure quote generated",
            data=foreclosure
        )
    
    def _handle_grievance(self, intent: ServiceIntent) -> ServiceResponse:
        grievance_id = f"GRV{intent.customer_id}_{intent.params.get('timestamp', '001')}"
        
        return ServiceResponse(
            status="SUCCESS",
            message="Grievance registered",
            data={
                "grievance_id": grievance_id,
                "customer_id": intent.customer_id,
                "issue_type": intent.params.get("issue_type"),
                "description": intent.params.get("description"),
                "status": "REGISTERED",
                "expected_resolution_days": 7
            }
        )
