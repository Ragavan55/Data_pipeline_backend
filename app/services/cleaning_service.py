# backend/app/services/cleaning_service.py
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from ..services.file_utils import read_dataset
import numpy as np

def basic_clean(df: pd.DataFrame) -> pd.DataFrame:
    """Simple cleaning: strip strings, fill NaNs with empty."""
    for c in df.select_dtypes(include=['object']).columns:
        df[c] = df[c].astype(str).str.strip()
    df = df.fillna("")
    return df

def detect_outliers_isolation_forest(df: pd.DataFrame, n_estimators: int = 100, contamination: float = 0.05) -> list[int]:
    """Detect outliers using Isolation Forest on numeric features."""
    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.shape[1] == 0:
        # If no numeric columns, try using string lengths as features (as in original)
        features = df.select_dtypes(include=['object']).applymap(len).fillna(0)
        if features.shape[1] == 0:
            return []
        iso = IsolationForest(n_estimators=n_estimators, contamination=contamination, random_state=42)
        preds = iso.fit_predict(features)
        outliers = list(df.index[preds == -1])
        return outliers

    iso = IsolationForest(n_estimators=n_estimators, contamination=contamination, random_state=42)
    preds = iso.fit_predict(numeric_df)
    outliers = list(df.index[preds == -1])
    return outliers

def impute_missing_values(df: pd.DataFrame, strategy: str = 'mean') -> pd.DataFrame:
    """Impute missing values using sklearn's SimpleImputer."""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        imputer = SimpleImputer(strategy=strategy)
        df[numeric_cols] = imputer.fit_transform(df[numeric_cols])

    # For categorical columns, fill with mode or constant
    categorical_cols = df.select_dtypes(include=['object']).columns
    if len(categorical_cols) > 0:
        imputer_cat = SimpleImputer(strategy='constant', fill_value='Unknown')
        df[categorical_cols] = imputer_cat.fit_transform(df[categorical_cols])

    return df

def standardize_text(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize text columns (e.g., capitalization, remove extra spaces)."""
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].str.strip().str.lower()
        # Add more standardization logic as needed (e.g., normalize whitespace)
    return df

def run_cleaning_pipeline(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, any]]:
    """Runs the full cleaning pipeline."""
    original_shape = df.shape
    df_clean = basic_clean(df.copy())
    df_clean = impute_missing_values(df_clean)
    df_clean = standardize_text(df_clean)

    # Detect outliers *after* basic cleaning
    outliers = detect_outliers_isolation_forest(df_clean)

    summary = {
        "original_rows": original_shape[0],
        "original_cols": original_shape[1],
        "cleaned_rows": df_clean.shape[0],
        "cleaned_cols": df_clean.shape[1],
        "outliers_found": outliers,
        "imputation_strategy": "mean/constant"
    }
    return df_clean, summary