import json
import uuid
from datetime import datetime
from pathlib import Path
from app.models.common_models import AuditEvent
from app.services.pii_masking_service import mask_pii_in_dict

class AuditLogger:
    def __init__(self, log_file: str = "logs/audit.log"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def log(self, event_type: str, data: dict):
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "data": mask_pii_in_dict(data)
        }
        
        with open(self.log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
    
    def log_event(self, event: AuditEvent):
        masked_payload = mask_pii_in_dict(event.payload)
        log_entry = {
            "event_id": event.event_id,
            "timestamp": event.timestamp.isoformat(),
            "session_id": event.session_id,
            "customer_id": event.customer_id,
            "event_type": event.event_type,
            "correlation_id": event.correlation_id,
            "payload": masked_payload
        }
        
        with open(self.log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
    
    def log_application(self, application_id: str, loan_type: str, customer_id: str, amount: float):
        self.log("APPLICATION_CREATED", {
            "application_id": application_id,
            "loan_type": loan_type,
            "customer_id": customer_id,
            "amount": amount
        })
    
    def log_decision(self, application_id: str, decision: str, reason_codes: list[str]):
        self.log("UNDERWRITING_DECISION", {
            "application_id": application_id,
            "decision": decision,
            "reason_codes": reason_codes
        })
    
    def log_agent_handoff(self, from_agent: str, to_agent: str, context: dict):
        self.log("AGENT_HANDOFF", {
            "from_agent": from_agent,
            "to_agent": to_agent,
            "context": context
        })
