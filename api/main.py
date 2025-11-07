from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional
import os

from api.database import get_db, init_db
from api.models import User, Conversation, Analytics
from api.auth import (
    UserCreate, UserLogin, UserResponse, Token,
    get_password_hash, verify_password, create_access_token,
    decode_access_token, get_tier_limits
)

# Initialize FastAPI app
app = FastAPI(
    title="Confident Connect API",
    description="Dating Communication Coaching Platform API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()
    print("✅ Database initialized!")

# Health check
@app.get("/")
async def root():
    return {
        "message": "Confident Connect API",
        "status": "active",
        "version": "1.0.0"
    }

# Authentication endpoints
@app.post("/api/auth/register", response_model=UserResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    existing_user = db.query(User).filter(
        (User.email == user_data.email) | (User.username == user_data.username)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or username already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_password,
        full_name=user_data.full_name,
        subscription_tier="free"
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create initial analytics record
    analytics = Analytics(user_id=new_user.id)
    db.add(analytics)
    db.commit()
    
    return new_user

@app.post("/api/auth/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Login user and return access token"""
    user = db.query(User).filter(User.email == user_data.email).first()
    
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Create access token
    access_token = create_access_token(data={"sub": user.email})
    
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user(token: str, db: Session = Depends(get_db)):
    """Get current user from token"""
    token_data = decode_access_token(token)
    
    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    
    user = db.query(User).filter(User.email == token_data.email).first()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user

# User endpoints
@app.get("/api/users/{user_id}/subscription")
async def get_subscription_info(user_id: int, db: Session = Depends(get_db)):
    """Get user subscription information and limits"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    tier_limits = get_tier_limits(user.subscription_tier)
    
    return {
        "subscription_tier": user.subscription_tier,
        "features": tier_limits,
        "created_at": user.created_at
    }

@app.put("/api/users/{user_id}/subscription")
async def update_subscription(
    user_id: int,
    new_tier: str,
    db: Session = Depends(get_db)
):
    """Update user subscription tier"""
    if new_tier not in ["free", "plus", "pro", "elite"]:
        raise HTTPException(status_code=400, detail="Invalid subscription tier")
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.subscription_tier = new_tier
    db.commit()
    
    return {
        "message": "Subscription updated successfully",
        "new_tier": new_tier
    }

# Analytics endpoints
@app.get("/api/analytics/{user_id}")
async def get_user_analytics(user_id: int, db: Session = Depends(get_db)):
    """Get user analytics and statistics"""
    analytics = db.query(Analytics).filter(Analytics.user_id == user_id).first()
    
    if not analytics:
        # Create analytics if doesn't exist
        analytics = Analytics(user_id=user_id)
        db.add(analytics)
        db.commit()
        db.refresh(analytics)
    
    # Get conversation count
    conversation_count = db.query(Conversation).filter(
        Conversation.user_id == user_id
    ).count()
    
    return {
        "conversations_started": analytics.conversations_started,
        "response_rate": analytics.response_rate,
        "average_conversation_length": analytics.average_conversation_length,
        "dates_secured": analytics.dates_secured,
        "most_successful_opener": analytics.most_successful_opener,
        "best_response_time": analytics.best_response_time,
        "total_conversations_analyzed": conversation_count,
        "updated_at": analytics.updated_at
    }

@app.put("/api/analytics/{user_id}")
async def update_analytics(
    user_id: int,
    metric: str,
    value: float,
    db: Session = Depends(get_db)
):
    """Update a specific analytics metric"""
    analytics = db.query(Analytics).filter(Analytics.user_id == user_id).first()
    
    if not analytics:
        analytics = Analytics(user_id=user_id)
        db.add(analytics)
    
    # Update the specified metric
    if hasattr(analytics, metric):
        setattr(analytics, metric, value)
        analytics.updated_at = datetime.utcnow()
        db.commit()
        return {"message": f"Updated {metric} successfully"}
    else:
        raise HTTPException(status_code=400, detail="Invalid metric name")

# Conversation endpoints
@app.get("/api/conversations/{user_id}")
async def get_user_conversations(
    user_id: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get user's conversation history"""
    conversations = db.query(Conversation).filter(
        Conversation.user_id == user_id
    ).order_by(Conversation.created_at.desc()).limit(limit).all()
    
    return conversations

@app.get("/api/conversations/detail/{conversation_id}")
async def get_conversation_detail(conversation_id: int, db: Session = Depends(get_db)):
    """Get detailed conversation analysis"""
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return conversation

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
