# backend/app/routes/deduplicate.py
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pathlib import Path
from ..core.config import settings
from ..services.file_utils import read_dataset
from ..services.deduplication_service import run_deduplication_pipeline
from ..models import Upload
from ..core.database import get_db

router = APIRouter(prefix="/deduplicate", tags=["deduplicate"])

@router.post("/run/{filename}")
def run_deduplication_only(
    filename: str,
    text_columns: list[str] = Query(default=[], alias="text_cols"), # Query parameter for columns
    db: Session = Depends(get_db)
):
    """Run only the deduplication pipeline on a specific file."""
    path = Path(settings.UPLOAD_DIR) / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    df = read_dataset(str(path))
    # Use provided columns or default to all object/string columns
    if not text_columns:
        text_columns = df.select_dtypes(include=['object']).columns.tolist()

    df_deduplicated, summary = run_deduplication_pipeline(df, text_columns)

    # Optionally, save the deduplicated file or update the database record
    upload_record = db.query(Upload).filter(Upload.filename == filename).first()
    if upload_record:
        # For this example, we just return the summary
        pass

    return {"summary": summary, "deduplicated_preview": df_deduplicated.head(5).to_dict(orient="records")}