# backend/app/services/scoring_service.py
import pandas as pd
from typing import Dict, Any

def calculate_data_quality_score(df: pd.DataFrame, report_data: Dict[str, Any]) -> float:
    """
    Calculates an overall data quality score based on various metrics.
    Score is between 0 (worst) and 1 (best).
    Weights can be adjusted based on importance.
    """
    completeness_weight = 0.4
    accuracy_weight = 0.3
    consistency_weight = 0.3

    # Completeness: % of non-null values
    total_cells = df.shape[0] * df.shape[1]
    null_cells = df.isnull().sum().sum()
    completeness = (total_cells - null_cells) / total_cells if total_cells > 0 else 0

    # Accuracy: Based on anomalies found (lower is better)
    anomaly_count = len(report_data.get("anomalies", []))
    accuracy = 1 - (anomaly_count / df.shape[0]) if df.shape[0] > 0 else 1 # Avoid division by zero

    # Consistency: Based on semantic issues (lower is better)
    semantic_issue_count = len(report_data.get("semantic_issues", []))
    consistency = 1 - (semantic_issue_count / df.shape[0]) if df.shape[0] > 0 else 1

    # Calculate weighted score
    dq_score = (
        completeness * completeness_weight +
        accuracy * accuracy_weight +
        consistency * consistency_weight
    )

    # Ensure score is between 0 and 1
    return max(0.0, min(1.0, dq_score))

# Example usage in the main analysis
# df_clean = ... # after cleaning
# report_data = { "anomalies": [...], "semantic_issues": [...] }
# score = calculate_data_quality_score(df_clean, report_data)