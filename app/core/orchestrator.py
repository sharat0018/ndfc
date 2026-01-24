from app.services.master_agent import MasterAgent

class Orchestrator:
    def __init__(self):
        self.master_agent = MasterAgent()
    
    def execute(self, request: dict) -> dict:
        return self.master_agent.process_request(request)
