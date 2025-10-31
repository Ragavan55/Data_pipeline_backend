# backend/app/models.py
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Float, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .core.database import Base

class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    original_name = Column(String)
    status = Column(String, default="uploaded") # uploaded, processed, error
    file_metadata = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    # New fields for advanced features
    schema_hash = Column(String) # For drift detection
    data_profile_id = Column(Integer, ForeignKey("profiles.id")) # Link to profile
    quality_score = Column(Float) # Overall score for this upload

    # Relationships
    profile = relationship("Profile", back_populates="upload")
    report = relationship("DataQualityReport", back_populates="upload", uselist=False)

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, ForeignKey("uploads.id"))
    profile_data = Column(JSON) # Stores the pandas-profiling report
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    upload = relationship("Upload", back_populates="profile")

class ValidationRule(Base):
    __tablename__ = "validation_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text)
    rule_logic = Column(Text) # Could be JSON or code string
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class DataQualityReport(Base):
    __tablename__ = "data_quality_reports"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, ForeignKey("uploads.id"), unique=True) # One report per upload
    report_data = Column(JSON) # Stores comprehensive analysis results
    quality_score = Column(Float) # Overall score from scoring_service
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship
    upload = relationship("Upload", back_populates="report")

class MLModel(Base):
    __tablename__ = "ml_models"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text)
    model_path = Column(String) # Path to saved model file
    trained_on = Column(DateTime(timezone=True), server_default=func.now())
    metrics = Column(JSON) # e.g., accuracy, precision, recall
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    history = Column(JSON, default=list) # Stores chat history as a list of messages