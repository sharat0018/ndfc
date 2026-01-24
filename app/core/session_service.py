from typing import Dict, Any
from datetime import datetime
from app.models.common_models import ConsentStatus

# Global session service instance
_session_service_instance = None

class SessionService:
    def __new__(cls):
        global _session_service_instance
        if _session_service_instance is None:
            _session_service_instance = super(SessionService, cls).__new__(cls)
            _session_service_instance.sessions = {}
            _session_service_instance.consents = {}
        return _session_service_instance
    
    def __init__(self):
        # Only initialize once
        if not hasattr(self, 'initialized'):
            self.sessions: Dict[str, Dict[str, Any]] = {}
            self.consents: Dict[tuple, ConsentStatus] = {}
            self.initialized = True
    
    def create_session(self, session_id: str, initial_data: dict = None) -> dict:
        self.sessions[session_id] = {
            "session_id": session_id,
            "created_at": datetime.now().isoformat(),
            "context": initial_data or {},
            "history": []
        }
        return self.sessions[session_id]
    
    def get_session(self, session_id: str) -> dict:
        return self.sessions.get(session_id, {})
    
    def update_context(self, session_id: str, key: str, value: Any):
        if session_id in self.sessions:
            self.sessions[session_id]["context"][key] = value
    
    def add_to_history(self, session_id: str, event: dict):
        if session_id in self.sessions:
            self.sessions[session_id]["history"].append({
                **event,
                "timestamp": datetime.now().isoformat()
            })
    
    def clear_session(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]
    
    def clear_context(self, session_id: str):
        """Clear conversation context while keeping session"""
        if session_id in self.sessions:
            self.sessions[session_id]["context"] = {}
            # Keep basic session info but clear conversation flow
            self.sessions[session_id]["context"]["conversation"] = {"step": "main_menu", "flow_completed": True}
    
    def get_consent(self, session_id: str, customer_id: str) -> ConsentStatus:
        key = (session_id, customer_id)
        return self.consents.get(key, ConsentStatus(status="NOT_ASKED"))
    
    def set_consent(self, session_id: str, customer_id: str, consent: ConsentStatus):
        key = (session_id, customer_id)
        self.consents[key] = consent
