from fastapi import APIRouter, HTTPException, Body, Query, Depends
from sqlalchemy.orm import Session
from pathlib import Path
from ..core.config import settings
from ..services.file_utils import read_dataset, calculate_schema_hash, check_schema_drift
from ..services.cleaning_service import run_cleaning_pipeline
from ..services.nlp_service import detect_language, semantic_similarity
from ..services.pii_service import mask_pii_dataframe
from ..services.profiling_service import generate_profile_report
from ..services.validation_service import apply_validation_rules, validate_with_pydantic
from ..services.enrichment_service import run_enrichment_pipeline
from ..services.deduplication_service import run_deduplication_pipeline
from ..services.scoring_service import calculate_data_quality_score
from ..schemas import AnalysisResult
from ..core.database import get_db
from ..models import Upload, DataQualityReport, Profile

router = APIRouter(prefix="/analyze", tags=["analyze"])

@router.post("/run", response_model=AnalysisResult)
async def run_full_pipeline(
    filename: str | None = Query(None),
    body: dict | None = Body(None),
    db: Session = Depends(get_db)
):
    """Run the full advanced data quality pipeline."""
    # Handle filename input (query param or body)
    if not filename:
        if body and isinstance(body, dict):
            filename = body.get("filename")
    if not filename:
        raise HTTPException(status_code=422, detail="filename query param or JSON body required")

    path = Path(settings.UPLOAD_DIR) / filename
    if not path.exists():
        raise HTTPException(404, "file not found")

    df = read_dataset(str(path))
    original_preview = df.head(5).to_dict(orient="records")

    # --- 1. Basic Cleaning ---
    df_clean, cleaning_summary = run_cleaning_pipeline(df)

    # --- 2. Schema Drift Check (Update Upload record) ---
    current_schema_hash = calculate_schema_hash(df_clean)
    schema_drift_detected = check_schema_drift(db, current_schema_hash)
    # Update the corresponding Upload record with schema_hash and drift status
    upload_record = db.query(Upload).filter(Upload.filename == filename).first()
    if upload_record:
        upload_record.schema_hash = current_schema_hash
        # You might want to store drift status as well
        db.add(upload_record)
        db.commit()

    # --- 3. Data Profiling ---
    profile_report = generate_profile_report(df_clean, title=f"Profile for {filename}")
    # Store profile in DB
    profile_db = Profile(upload_id=upload_record.id, profile_data=profile_report)
    db.add(profile_db)
    db.commit()
    db.refresh(profile_db) # Get the new ID

    # --- 4. Data Validation ---
    validation_results = apply_validation_rules(df_clean, db)
    pydantic_validation_results = validate_with_pydantic(df_clean)
    # Combine results
    combined_validation_results = {**validation_results, **pydantic_validation_results}

    # --- 5. Language Detection (Reuse existing logic) ---
    languages = {}
    for i, row in df_clean.iterrows():
        for c in df_clean.columns:
            val = str(row[c])[:200]
            if val.strip():
                lang = detect_language(val)
                languages.setdefault(lang, 0)
                languages[lang] += 1
                break # Detect language for first non-empty text field per row

    # --- 6. Semantic Similarity Check (Reuse existing logic) ---
    semantic_issues = []
    for i, row in df_clean.iterrows():
        for c in df_clean.columns:
            a = str(row[c])
            b = a  # Placeholder for translated variant
            score = semantic_similarity(a, b)
            if score < 0.7:
                semantic_issues.append({"row": int(i), "col": c, "score": score})

    # --- 7. PII Masking ---
    df_masked = mask_pii_dataframe(df_clean.copy())
    pii_masked_preview = df_masked.head(5).to_dict(orient="records")

    # --- 8. Data Enrichment ---
    df_enriched, enrichment_summary = run_enrichment_pipeline(df_clean)

    # --- 9. Deduplication ---
    # Assuming text columns for deduplication, you might need to specify them
    text_cols = df_enriched.select_dtypes(include=['object']).columns.tolist()
    df_deduplicated, deduplication_summary = run_deduplication_pipeline(df_enriched, text_cols)

    # --- 10. Calculate Final Quality Score ---
    # Prepare report data for scoring
    report_data_for_score = {
        "anomalies": df_clean.index[df_clean.index.isin(cleaning_summary.get("anomalies_found", []))].tolist(),
        "semantic_issues": semantic_issues
    }
    final_quality_score = calculate_data_quality_score(df_deduplicated, report_data_for_score)

    # --- 11. Store Final Report in DB ---
    final_report_data = {
        "rows": len(df_deduplicated),
        "columns": list(df_deduplicated.columns),
        "preview": original_preview,
        "anomalies": cleaning_summary.get("anomalies_found", []),
        "languages": languages,
        "semantic_issues": semantic_issues,
        "pii_masked_preview": pii_masked_preview,
        "profile_id": profile_db.id,
        "validation_results": combined_validation_results,
        "enrichment_summary": enrichment_summary,
        "deduplication_summary": deduplication_summary,
        "cleansing_summary": cleaning_summary
    }
    final_report_db = DataQualityReport(
        upload_id=upload_record.id,
        report_data=final_report_data,
        quality_score=final_quality_score
    )
    db.add(final_report_db)
    db.commit()
    db.refresh(final_report_db)

    # Update Upload record with final score
    if upload_record:
        upload_record.quality_score = final_quality_score
        db.add(upload_record)
        db.commit()

    # --- Return Final Analysis Result ---
    return AnalysisResult(
        rows=len(df_deduplicated),
        columns=list(df_deduplicated.columns),
        preview=original_preview,
        anomalies=cleaning_summary.get("anomalies_found", []),
        languages=languages,
        semantic_issues=semantic_issues[:50], # Limit for response
        pii_masked_preview=pii_masked_preview,
        data_profile=profile_report,
        validation_results=combined_validation_results,
        quality_score=final_quality_score,
        enrichment_summary=enrichment_summary,
        deduplication_summary=deduplication_summary,
        cleansing_summary=cleaning_summary
    )

# Add other routes for specific pipeline stages if needed
# e.g., /clean, /profile, /validate, etc.