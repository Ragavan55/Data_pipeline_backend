from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime

# --- Existing Schemas ---
class UploadBase(BaseModel):
    original_name: str

class UploadCreate(UploadBase):
    pass

class Upload(UploadBase):
    id: int
    filename: str
    status: str
    file_meta dict
    created_at: datetime
    schema_hash: Optional[str]
    data_profile_id: Optional[int]
    quality_score: Optional[float]

    class Config:
        from_attributes = True

# --- New Schemas for Advanced Features ---

class ProfileBase(BaseModel):
    upload_id: int

class ProfileCreate(ProfileBase):
    profile_ dict

class Profile(ProfileBase):
    id: int
    profile_ dict
    created_at: datetime

    class Config:
        from_attributes = True

class ValidationRuleBase(BaseModel):
    name: str
    description: str
    rule_logic: str
    active: bool = True

class ValidationRuleCreate(ValidationRuleBase):
    pass

class ValidationRule(ValidationRuleBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class DataQualityReportBase(BaseModel):
    upload_id: int

class DataQualityReportCreate(DataQualityReportBase):
    report_ dict
    quality_score: float

class DataQualityReport(DataQualityReportBase):
    id: int
    report_data: dict
    quality_score: float
    created_at: datetime

    class Config:
        from_attributes = True

class MLModelBase(BaseModel):
    name: str
    description: str

class MLModelCreate(MLModelBase):
    # model_file: UploadFile # If uploading model directly
    pass

class MLModel(MLModelBase):
    id: int
    model_path: str
    trained_on: datetime
    metrics: dict
    created_at: datetime

    class Config:
        from_attributes = True

class ChatSessionBase(BaseModel):
    session_id: str

class ChatSessionCreate(ChatSessionBase):
    pass

class ChatSession(ChatSessionBase):
    id: int
    created_at: datetime
    history: List[Dict[str, Any]]

    class Config:
        from_attributes = True

class ChatQuery(BaseModel):
    session_id: str
    query: str
    language: str = "en" # Default to English

class ChatResponse(BaseModel):
    session_id: str
    response: str
    timestamp: datetime
    error: Optional[str] = None

# --- Analysis Result Schema ---
class AnalysisResult(BaseModel):
    rows: int
    columns: List[str]
    preview: List[Dict[str, Any]]
    anomalies: List[int]
    languages: Dict[str, int]
    semantic_issues: List[Dict[str, Any]]
    pii_masked_preview: List[Dict[str, Any]]
    # New fields
    data_profile: Optional[Dict[str, Any]] = None
    validation_results: Optional[Dict[str, Any]] = None
    quality_score: Optional[float] = None
    enrichment_summary: Optional[Dict[str, Any]] = None
    deduplication_summary: Optional[Dict[str, Any]] = None
    cleansing_summary: Optional[Dict[str, Any]] = None

# --- Ingestion Result Schema ---
class IngestionResult(BaseModel):
    upload_id: int
    filename: str
    original_name: str
    status: str
    file_metadata: dict
    schema_hash: Optional[str]
    created_at: datetime