# backend/app/routes/ml.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from ..schemas import MLModel as MLModelSchema
from ..core.database import get_db
from ..models import MLModel as MLModelModel
import os
from pathlib import Path
from ..core.config import settings

router = APIRouter(prefix="/ml", tags=["ml"])

@router.post("/train")
def train_model_on_cleaned_data(
    filename: str, # Name of the *cleaned* data file
    model_name: str, # Name for the new model
    description: str = "", # Optional description
    db: Session = Depends(get_db)
):
    """Placeholder for training a model on a specific cleaned dataset."""
    # This is a complex endpoint requiring ML libraries and logic.
    # It would involve:
    # 1. Loading the specified cleaned file
    # 2. Preparing features and target
    # 3. Training a model (e.g., using sklearn)
    # 4. Saving the model file to a specific path
    # 5. Storing model metadata (name, path, metrics) in the DB

    # For now, just create a placeholder record and return a message.
    model_path = f"models/{model_name}.pkl" # Example path
    model_dir = Path(settings.UPLOAD_DIR).parent / "models" # Or a dedicated models dir
    model_dir.mkdir(exist_ok=True)
    full_model_path = model_dir / f"{model_name}.pkl"
    # Here you would actually train and save the model: joblib.dump(trained_model, full_model_path)

    new_model = MLModelModel(
        name=model_name,
        description=description,
        model_path=str(full_model_path.relative_to(Path(settings.UPLOAD_DIR).parent))
    )
    db.add(new_model)
    db.commit()
    db.refresh(new_model)

    return {
        "message": f"Model training process started for {filename}. Model saved as {model_name}. Placeholder record created.",
        "model_info": MLModelSchema.model_validate(new_model)
    }

@router.get("/models", response_model=list[MLModelSchema])
def list_trained_models(db: Session = Depends(get_db)):
    """List all trained models."""
    models = db.query(MLModelModel).all()
    return models