from app.models.common_models import SectorType

class SectorRouter:
    def route(self, intent: dict) -> SectorType:
        intent_type = intent.get("type", "").upper()
        
        # Chat intents - route to service for processing
        if intent_type == "CHAT":
            return "SERVICE"
        
        # Lending intents
        if any(keyword in intent_type for keyword in ["LOAN", "LENDING", "BORROW", "CREDIT"]):
            return "LENDING"
        
        # Service intents
        if any(keyword in intent_type for keyword in ["STATUS", "STATEMENT", "EMI", "REPAYMENT", "GRIEVANCE", "FORECLOSURE"]):
            return "SERVICE"
        
        # Wealth intents
        if any(keyword in intent_type for keyword in ["INVEST", "MUTUAL_FUND", "WEALTH", "SIP"]):
            return "WEALTH"
        
        # Insurance intents
        if any(keyword in intent_type for keyword in ["INSURANCE", "PROTECTION", "COVER"]):
            return "INSURANCE"
        
        # Default to service
        return "SERVICE"
