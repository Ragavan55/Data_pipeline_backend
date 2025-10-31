# backend/app/routes/clean.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pathlib import Path
from ..core.config import settings
from ..services.file_utils import read_dataset
from ..services.cleaning_service import run_cleaning_pipeline
from ..models import Upload
from ..core.database import get_db

router = APIRouter(prefix="/clean", tags=["clean"])

@router.post("/run/{filename}")
def run_cleaning_only(filename: str, db: Session = Depends(get_db)):
    """Run only the cleaning pipeline on a specific file."""
    path = Path(settings.UPLOAD_DIR) / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    df = read_dataset(str(path))
    df_cleaned, summary = run_cleaning_pipeline(df)

    # Optionally, save the cleaned file or update the database record
    # Example: Update the upload record with a 'cleaned' status or path
    upload_record = db.query(Upload).filter(Upload.filename == filename).first()
    if upload_record:
        # For this example, we just return the summary
        pass

    return {"summary": summary, "cleaned_preview": df_cleaned.head(5).to_dict(orient="records")}