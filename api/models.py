from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    subscription_tier = Column(String, default="free")  # free, plus, pro, elite
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    # User preferences
    dating_goal = Column(String)  # long-term, casual, improve-skills, exploring
    communication_style = Column(String)  # formal, eager, passive, etc.
    
    # Relationships
    conversations = relationship("Conversation", back_populates="user")
    analytics = relationship("Analytics", back_populates="user")
    learning_progress = relationship("LearningProgress", back_populates="user")
    practice_sessions = relationship("PracticeSession", back_populates="user")


class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Conversation data
    conversation_text = Column(Text, nullable=False)
    platform = Column(String)  # tinder, bumble, hinge, etc.
    conversation_stage = Column(String)  # opening, early, mid, planning-date
    uploaded_image_path = Column(String)  # path to screenshot
    
    # Analysis results
    interest_level = Column(Float)  # 0-100
    conversation_health_score = Column(Float)  # 0-100
    tone_analysis = Column(JSON)  # detailed tone breakdown
    ai_insights = Column(Text)
    
    # Suggestions
    suggested_responses = Column(JSON)  # array of response objects
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="conversations")
    responses = relationship("Response", back_populates="conversation")


class Response(Base):
    __tablename__ = "responses"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    
    response_text = Column(Text, nullable=False)
    response_tier = Column(String)  # safe, engaging, bold
    explanation = Column(Text)
    confidence_level = Column(Float)  # 0-100
    
    # User interaction
    was_selected = Column(Boolean, default=False)
    was_edited = Column(Boolean, default=False)
    user_edited_version = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    conversation = relationship("Conversation", back_populates="responses")


class ProfileAnalysis(Base):
    __tablename__ = "profile_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Profile data
    bio_text = Column(Text)
    photo_paths = Column(JSON)  # array of photo paths
    platform = Column(String)
    
    # Analysis results
    bio_score = Column(Float)  # 0-100
    bio_suggestions = Column(JSON)
    photo_analyses = Column(JSON)  # array of photo analysis objects
    overall_profile_score = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class Analytics(Base):
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Metrics
    conversations_started = Column(Integer, default=0)
    response_rate = Column(Float, default=0.0)  # percentage
    average_conversation_length = Column(Float, default=0.0)
    dates_secured = Column(Integer, default=0)
    
    # Weekly/Monthly tracking
    week_start = Column(DateTime)
    month_start = Column(DateTime)
    
    # Success tracking
    most_successful_opener = Column(Text)
    best_response_time = Column(String)  # time of day
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="analytics")


class LearningProgress(Base):
    __tablename__ = "learning_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    module_id = Column(String, nullable=False)  # module1, module2, etc.
    module_name = Column(String)
    
    # Progress
    is_started = Column(Boolean, default=False)
    is_completed = Column(Boolean, default=False)
    progress_percentage = Column(Float, default=0.0)
    
    # Lessons completed
    lessons_completed = Column(JSON)  # array of lesson IDs
    quiz_scores = Column(JSON)  # array of quiz results
    
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    last_accessed = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="learning_progress")


class PracticeSession(Base):
    __tablename__ = "practice_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Session details
    scenario_type = Column(String)  # first-conversation, planning-date, etc.
    personality_type = Column(String)  # outgoing, shy, sarcastic, etc.
    
    # Conversation log
    conversation_log = Column(JSON)  # array of message objects
    
    # Scoring
    overall_score = Column(Float)  # 0-100
    feedback = Column(JSON)  # detailed feedback object
    
    duration_minutes = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="practice_sessions")


class Opener(Base):
    __tablename__ = "openers"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Input data
    profile_bio = Column(Text)
    shared_interests = Column(JSON)
    platform = Column(String)
    
    # Generated openers
    openers = Column(JSON)  # array of opener objects with style categories
    
    # User selection
    selected_opener = Column(Text)
    was_successful = Column(Boolean)
    
    created_at = Column(DateTime, default=datetime.utcnow)
