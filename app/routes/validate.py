# backend/app/routes/validate.py
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from ..schemas import ValidationRuleCreate, ValidationRule
from ..core.database import get_db
from ..models import ValidationRule as ValidationRuleModel
from ..services.validation_service import apply_validation_rules, validate_with_pydantic
from pathlib import Path
from ..core.config import settings
from ..services.file_utils import read_dataset

router = APIRouter(prefix="/validate", tags=["validate"])

@router.post("/rule", response_model=ValidationRule)
def create_validation_rule(rule: ValidationRuleCreate, db: Session = Depends(get_db)):
    """Create a new validation rule."""
    db_rule = ValidationRuleModel(**rule.model_dump())
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    return db_rule

@router.get("/rule/{rule_id}", response_model=ValidationRule)
def get_validation_rule(rule_id: int, db: Session = Depends(get_db)):
    """Get a specific validation rule."""
    rule = db.query(ValidationRuleModel).filter(ValidationRuleModel.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule

@router.get("/run/{filename}") # Example return type, could be more specific
def run_validation_on_file(filename: str, db: Session = Depends(get_db)):
    """Run all active validation rules on a specific uploaded file."""
    path = Path(settings.UPLOAD_DIR) / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    df = read_dataset(str(path))

    # Apply rules from DB
    rule_results = apply_validation_rules(df, db)

    # Apply Pydantic schema validation
    pydantic_results = validate_with_pydantic(df)

    # Combine results
    combined_results = {**rule_results, **pydantic_results}
    return combined_results