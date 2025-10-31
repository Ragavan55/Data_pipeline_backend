# backend/app/routes/enrich.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pathlib import Path
from ..core.config import settings
from ..services.file_utils import read_dataset
from ..services.enrichment_service import run_enrichment_pipeline
from ..models import Upload
from ..core.database import get_db

router = APIRouter(prefix="/enrich", tags=["enrich"])

@router.post("/run/{filename}")
def run_enrichment_only(filename: str, db: Session = Depends(get_db)):
    """Run only the enrichment pipeline on a specific file."""
    path = Path(settings.UPLOAD_DIR) / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    df = read_dataset(str(path))
    df_enriched, summary = run_enrichment_pipeline(df)

    # Optionally, save the enriched file or update the database record
    upload_record = db.query(Upload).filter(Upload.filename == filename).first()
    if upload_record:
        # For this example, we just return the summary
        pass

    return {"summary": summary, "enriched_preview": df_enriched.head(5).to_dict(orient="records")}