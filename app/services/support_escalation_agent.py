from datetime import datetime

class SupportEscalationAgent:
    def escalate_for_manual_review(self, application_id: str, reason_codes: list[str], context: dict) -> dict:
        return {
            "escalation_id": f"ESC{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "application_id": application_id,
            "escalation_reason": reason_codes,
            "context": context,
            "assigned_to": "UNDERWRITING_TEAM",
            "priority": self._determine_priority(reason_codes),
            "status": "PENDING_REVIEW",
            "created_at": datetime.now().isoformat()
        }
    
    def _determine_priority(self, reason_codes: list[str]) -> str:
        high_priority_flags = ["FRAUD_FLAG", "MULTIPLE_BOUNCES", "HIGH_DPD"]
        
        for code in reason_codes:
            if code in high_priority_flags:
                return "HIGH"
        
        return "MEDIUM"
    
    def handle_grievance_escalation(self, grievance_id: str, customer_id: str, issue_details: dict) -> dict:
        return {
            "escalation_id": f"GESC{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "grievance_id": grievance_id,
            "customer_id": customer_id,
            "issue_details": issue_details,
            "escalated_to": "CUSTOMER_CARE_MANAGER",
            "status": "ESCALATED",
            "sla_hours": 48,
            "created_at": datetime.now().isoformat()
        }
