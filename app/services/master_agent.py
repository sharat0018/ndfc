from datetime import datetime
from app.core.session_service import SessionService
from app.core.audit_logger import AuditLogger
from app.core.sector_router import SectorRouter
from app.services.lending_sector_agent import LendingSectorAgent
from app.services.service_sector_agent import ServiceSectorAgent

class MasterAgent:
    def __init__(self):
        self.session_service = SessionService()
        self.audit_logger = AuditLogger()
        self.sector_router = SectorRouter()
        self.lending_agent = LendingSectorAgent()
        self.service_agent = ServiceSectorAgent()
    
    def process_request(self, request: dict) -> dict:
        print("\n" + "="*80)
        print("🎯 MASTER AGENT: Request received")
        print(f"   Product: {request.get('type')}")
        print(f"   Customer: {request.get('applicant', {}).get('name', 'Unknown')}")
        print("="*80)
        
        # Get or create session
        session_id = request.get("session_id", f"SESSION_{datetime.now().strftime('%Y%m%d%H%M%S')}")
        session = self.session_service.get_session(session_id)
        if not session:
            session = self.session_service.create_session(session_id, request)
            print(f"✓ Session created: {session_id}")
        else:
            print(f"✓ Session retrieved: {session_id}")
        
        # Route to sector
        sector = self.sector_router.route(request)
        print(f"✓ Routed to: {sector} SECTOR")
        
        self.audit_logger.log_agent_handoff(
            from_agent="MASTER_AGENT",
            to_agent=f"{sector}_SECTOR_AGENT",
            context={"session_id": session_id, "request_type": request.get("type")}
        )
        
        # Delegate to sector agent
        if sector == "LENDING":
            print(f"\n→ Handing off to LENDING SECTOR AGENT...\n")
            result = self.lending_agent.process(request, session_id)
        elif sector == "SERVICE":
            print(f"\n→ Handing off to SERVICE SECTOR AGENT...\n")
            result = self.service_agent.process(request, session_id)
        elif sector == "WEALTH":
            result = {"status": "NOT_IMPLEMENTED", "message": "Wealth sector coming soon"}
        elif sector == "INSURANCE":
            result = {"status": "NOT_IMPLEMENTED", "message": "Insurance sector coming soon"}
        else:
            result = {"status": "ERROR", "message": "Unknown sector"}
        
        # Update session history
        self.session_service.add_to_history(session_id, {
            "sector": sector,
            "result": result,
            "message": request.get("message", "")
        })
        
        print("\n" + "="*80)
        print(f"✅ MASTER AGENT: Request completed")
        print(f"   Status: {result.get('status')}")
        print("="*80 + "\n")
        
        return {
            "session_id": session_id,
            "sector": sector,
            "result": result
        }
