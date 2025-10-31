from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from .config import settings
import os

# --- Updated Models for Advanced Features ---
from datetime import datetime

Base = declarative_base()

class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    original_name = Column(String)
    status = Column(String, default="uploaded") # uploaded, processed, error
    file_metadata = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), default=datetime.now)
    # New fields for advanced features
    schema_hash = Column(String) # For drift detection
    data_profile_id = Column(Integer, ForeignKey("profiles.id")) # Link to profile
    quality_score = Column(Float) # Overall score for this upload

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, ForeignKey("uploads.id"))
    profile_data = Column(JSON) # Stores the pandas-profiling report
    created_at = Column(DateTime(timezone=True), default=datetime.now)

class ValidationRule(Base):
    __tablename__ = "validation_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    description = Column(Text)
    rule_logic = Column(Text) # Could be JSON or code string
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=datetime.now)

class DataQualityReport(Base):
    __tablename__ = "data_quality_reports"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, ForeignKey("uploads.id"))
    report_data = Column(JSON) # Stores comprehensive analysis results
    quality_score = Column(Float) # Overall score from scoring_service
    created_at = Column(DateTime(timezone=True), default=datetime.now)

class MLModel(Base):
    __tablename__ = "ml_models"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    description = Column(Text)
    model_path = Column(String) # Path to saved model file
    trained_on = Column(DateTime(timezone=True), default=datetime.now)
    metrics = Column(JSON) # e.g., accuracy, precision, recall
    created_at = Column(DateTime(timezone=True), default=datetime.now)

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True)
    created_at = Column(DateTime(timezone=True), default=datetime.now)
    history = Column(JSON, default=list) # Stores chat history

# --- End of Models ---

engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()