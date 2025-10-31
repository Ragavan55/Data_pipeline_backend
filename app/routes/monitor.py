# backend/app/routes/monitor.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models import DataQualityReport, Upload
from ..core.database import get_db
import json

router = APIRouter(prefix="/monitor", tags=["monitor"])

@router.get("/quality-trend")
def get_quality_score_trend(db: Session = Depends(get_db)):
    """Get historical quality scores over time."""
    # Join Upload and Report tables to get score and timestamp
    results = db.query(Upload.created_at, DataQualityReport.quality_score).join(DataQualityReport).all()
    trend_data = [{"timestamp": r.created_at.isoformat(), "score": r.quality_score} for r in results]
    return trend_data

@router.get("/recent-issues")
def get_recent_issues(db: Session = Depends(get_db)):
    """Get recent issues (e.g., low scores, schema drifts) - example logic."""
    # Example: Find uploads with low quality scores
    low_score_uploads = db.query(Upload).join(DataQualityReport).filter(DataQualityReport.quality_score < 0.7).all()
    issues = []
    for upload in low_score_uploads:
        # Fetch the full report to get details
        report = db.query(DataQualityReport).filter(DataQualityReport.upload_id == upload.id).first()
        if report:
             issues.append({
                 "upload_id": upload.id,
                 "filename": upload.filename,
                 "created_at": upload.created_at.isoformat(),
                 "quality_score": report.quality_score,
                 "summary": {
                     "anomalies": len(report.report_data.get("anomalies", [])),
                     "semantic_issues": len(report.report_data.get("semantic_issues", [])),
                     "cleansing_summary": report.report_data.get("cleansing_summary", {})
                 }
             })
    return issues