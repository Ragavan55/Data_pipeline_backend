# backend/app/services/monitoring_service.py
# This service could contain helper functions for monitoring logic,
# potentially used by the monitor route or scheduled tasks.

from sqlalchemy.orm import Session
from ..models import DataQualityReport, Upload
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def check_quality_thresholds(db: Session, upload_id: int, threshold: float = 0.7):
    """Checks if the quality score for an upload is below a given threshold."""
    report = db.query(DataQualityReport).filter(DataQualityReport.upload_id == upload_id).first()
    if report and report.quality_score < threshold:
        logger.warning(f"Upload ID {upload_id} has a low quality score: {report.quality_score}")
        # Here you could trigger an alert (e.g., send email, log to external system)
        return True
    return False

def get_trend_data(db: Session, days: int = 30):
    """Retrieves quality score trend data."""
    cutoff_date = datetime.now() - timedelta(days=days)
    results = db.query(Upload.created_at, DataQualityReport.quality_score).join(DataQualityReport).filter(Upload.created_at >= cutoff_date).all()
    return [{"timestamp": r.created_at.isoformat(), "score": r.quality_score} for r in results]

# Example for scheduled checks (using e.g., Celery Beat)
# def scheduled_quality_check():
#     # Logic to run periodic checks
#     pass