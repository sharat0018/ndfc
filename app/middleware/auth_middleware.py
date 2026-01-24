from fastapi import Request, HTTPException, Header
from typing import Optional
from app.services.auth_service import AuthService

async def verify_token(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
        
        payload = AuthService.decode_token(token)
        return payload
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))
