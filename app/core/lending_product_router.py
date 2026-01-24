from app.models.common_models import LoanType

class LendingProductRouter:
    def route(self, intent: dict) -> LoanType:
        intent_text = str(intent).upper()
        
        if any(keyword in intent_text for keyword in ["PERSONAL", "PL", "PERSONAL_LOAN"]):
            return "PERSONAL_LOAN"
        
        if any(keyword in intent_text for keyword in ["HOME", "HL", "HOUSING", "HOME_LOAN"]):
            return "HOME_LOAN"
        
        if any(keyword in intent_text for keyword in ["BUSINESS", "BL", "SME", "BUSINESS_LOAN"]):
            return "BUSINESS_LOAN"
        
        if any(keyword in intent_text for keyword in ["VEHICLE", "CAR", "TWO_WHEELER", "AUTO"]):
            return "VEHICLE_LOAN"
        
        if any(keyword in intent_text for keyword in ["LAP", "PROPERTY", "LOAN_AGAINST_PROPERTY"]):
            return "LOAN_AGAINST_PROPERTY"
        
        if any(keyword in intent_text for keyword in ["LAS", "SECURITIES", "SHARES", "LOAN_AGAINST_SECURITIES"]):
            return "LOAN_AGAINST_SECURITIES"
        
        # Default to personal loan
        return "PERSONAL_LOAN"
