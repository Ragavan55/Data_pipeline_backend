import os
import pandas as pd
from pathlib import Path
import hashlib
from ..core.config import settings
from sqlalchemy.orm import Session
from ..models import Upload

Path(settings.UPLOAD_DIR). mkdir(parents=True, exist_ok=True)

ALLOWED = {".csv", ".xlsx", ".xls", ".json"}

def save_upload_file(destination: str, fileobj) -> str:
    with open(destination, "wb") as buffer:
        buffer.write(fileobj.read())
    return destination

def read_dataset(path: str) -> pd.DataFrame:
    ext = Path(path).suffix.lower()
    if ext == ".csv":
        return pd.read_csv(path)
    elif ext in {".xls", ".xlsx"}:
        return pd.read_excel(path)
    elif ext == ".json":
        return pd.read_json(path)
    else:
        raise ValueError("Unsupported file type")

def calculate_schema_hash(df: pd.DataFrame) -> str:
    """Generate a hash of the DataFrame's schema (columns and types)."""
    schema_str = str(sorted(df.dtypes.to_dict().items()))
    return hashlib.md5(schema_str.encode()).hexdigest()

def check_schema_drift(db: Session, current_schema_hash: str) -> bool:
    """Check if the current schema hash differs from the last one in the database."""
    last_upload = db.query(Upload).order_by(Upload.created_at.desc()).first()
    if last_upload and last_upload.schema_hash:
        return last_upload.schema_hash != current_schema_hash
    return False # No previous schema to compare