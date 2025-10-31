# ingest.py
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models import Upload
from ..schemas import UploadRead
from ..services.file_utils import save_upload_file, read_dataset
from ..core.config import settings
import os
from pathlib import Path

router = APIRouter(prefix="/ingest", tags=["ingest"])

@router.post("/upload", response_model=UploadRead)
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    ext = Path(file.filename).suffix.lower()
    if ext not in {".csv", ".xlsx", ".xls", ".json"}:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    dest = os.path.join(settings.UPLOAD_DIR, f"{file.filename}")
    contents = await file.read()
    with open(dest, "wb") as f:
        f.write(contents)
    db_obj = Upload(
        filename=os.path.basename(dest),
        original_name=file.filename,
        status="uploaded",
        file_metadata={}
    )   
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    # read preview metadata
    try:
        df = read_dataset(dest)
        db_obj.file_metadata = {"rows": len(df), "cols": list(df.columns[:10])}
        db.add(db_obj); db.commit(); db.refresh(db_obj)
    except Exception as e:
        db_obj.file_metadata  = {"error": str(e)}
        db.add(db_obj); db.commit(); db.refresh(db_obj)
    return db_obj
