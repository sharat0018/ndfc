import jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class AuthService:
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        return pwd_context.hash(password)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
        to_encode = data.copy()
        expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    @staticmethod
    def decode_token(token: str) -> dict:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            raise Exception("Token expired")
        except jwt.JWTError:
            raise Exception("Invalid token")

class RBACService:
    ROLES = {
        "ADMIN": ["*"],
        "DSA": ["loan:apply", "loan:view", "customer:view"],
        "OPS": ["loan:view", "loan:approve", "document:verify"],
        "CUSTOMER": ["loan:apply", "loan:view:own", "document:upload"]
    }
    
    @staticmethod
    def has_permission(role: str, permission: str) -> bool:
        role_permissions = RBACService.ROLES.get(role, [])
        return "*" in role_permissions or permission in role_permissions
