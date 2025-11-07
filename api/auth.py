from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
import os

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production-2024")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Pydantic models
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class UserCreate(BaseModel):
    email: str
    username: str
    password: str
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    subscription_tier: str
    dating_goal: Optional[str]
    
    class Config:
        from_attributes = True

# Password utilities
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

# JWT token utilities
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[TokenData]:
    """Decode and verify a JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            return None
        return TokenData(email=email)
    except JWTError:
        return None

# Subscription tier utilities
SUBSCRIPTION_FEATURES = {
    "free": {
        "conversation_analyses_per_week": 5,
        "opener_suggestions": 3,
        "real_time_coach": False,
        "profile_optimizer": False,
        "learning_modules": ["module1"],
        "practice_sessions_per_week": 3,
        "analytics": "basic"
    },
    "plus": {
        "conversation_analyses_per_week": -1,  # unlimited
        "opener_suggestions": 5,
        "real_time_coach": True,
        "profile_optimizer": "basic",
        "learning_modules": ["module1", "module2", "module3", "module4", "module5"],
        "practice_sessions_per_week": -1,  # unlimited
        "analytics": "standard"
    },
    "pro": {
        "conversation_analyses_per_week": -1,
        "opener_suggestions": 5,
        "real_time_coach": True,
        "profile_optimizer": "advanced",
        "learning_modules": ["module1", "module2", "module3", "module4", "module5"],
        "practice_sessions_per_week": -1,
        "analytics": "advanced",
        "priority_ai": True,
        "monthly_coaching": True
    },
    "elite": {
        "conversation_analyses_per_week": -1,
        "opener_suggestions": 5,
        "real_time_coach": True,
        "profile_optimizer": "advanced",
        "learning_modules": ["module1", "module2", "module3", "module4", "module5"],
        "practice_sessions_per_week": -1,
        "analytics": "advanced",
        "priority_ai": True,
        "weekly_coaching": True,
        "vip_community": True
    }
}

def check_feature_access(subscription_tier: str, feature: str) -> bool:
    """Check if a subscription tier has access to a feature"""
    tier_features = SUBSCRIPTION_FEATURES.get(subscription_tier, SUBSCRIPTION_FEATURES["free"])
    return tier_features.get(feature, False)

def get_tier_limits(subscription_tier: str) -> dict:
    """Get the limits for a subscription tier"""
    return SUBSCRIPTION_FEATURES.get(subscription_tier, SUBSCRIPTION_FEATURES["free"])
