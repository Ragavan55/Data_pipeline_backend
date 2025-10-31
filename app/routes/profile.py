# backend/app/routes/profile.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..schemas import Profile as ProfileSchema
from ..core.database import get_db
from ..models import Profile, Upload

router = APIRouter(prefix="/profile", tags=["profile"])

@router.get("/{upload_id}", response_model=ProfileSchema)
def get_profile_by_upload_id(upload_id: int, db: Session = Depends(get_db)):
    """Get the profile report associated with a specific upload."""
    upload = db.query(Upload).filter(Upload.id == upload_id).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")

    profile = db.query(Profile).filter(Profile.upload_id == upload_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found for this upload")

    return profile