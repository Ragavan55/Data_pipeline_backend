# backend/app/services/profiling_service.py
import pandas as pd
from ydata_profiling import ProfileReport
import json
import tempfile
import os
from pathlib import Path

def generate_profile_report(df: pd.DataFrame, title: str = "Data Quality Report") -> dict:
    """
    Generates a comprehensive data profile report using ydata-profiling.
    Returns the report as a dictionary.
    """
    try:
        profile = ProfileReport(
            df,
            title=title,
            explorative=True,
            dark_mode=False,
            minimal=False,
            # Add other config options as needed
        )
        # Get the report as a dictionary
        report_dict = profile.to_dict()
        return report_dict
    except Exception as e:
        print(f"Error generating profile report: {e}")
        # Fallback: return basic stats
        return {
            "summary": {
                "rows": len(df),
                "columns": list(df.columns),
                "types": df.dtypes.to_dict(),
                "missing": df.isnull().sum().to_dict(),
                "unique": df.nunique().to_dict()
            }
        }

# Example usage within the main analysis pipeline
# def run_profiling_pipeline(df: pd.DataFrame) -> dict:
#     profile_report = generate_profile_report(df)
#     return profile_report