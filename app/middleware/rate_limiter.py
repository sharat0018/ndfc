from fastapi import Request, HTTPException
from datetime import datetime, timedelta
from collections import defaultdict

class RateLimiter:
    def __init__(self):
        self.requests = defaultdict(list)
        self.limits = {
            "default": {"requests": 100, "window": 60},
            "loan_apply": {"requests": 5, "window": 3600},
            "document_upload": {"requests": 20, "window": 3600}
        }
    
    async def check_rate_limit(self, request: Request, endpoint: str = "default"):
        client_id = request.client.host
        limit_config = self.limits.get(endpoint, self.limits["default"])
        
        now = datetime.now()
        window_start = now - timedelta(seconds=limit_config["window"])
        
        self.requests[client_id] = [req_time for req_time in self.requests[client_id] if req_time > window_start]
        
        if len(self.requests[client_id]) >= limit_config["requests"]:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        self.requests[client_id].append(now)
        return True
