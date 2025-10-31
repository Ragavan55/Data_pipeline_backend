# backend/app/services/pii_service.py
import re
import pandas as pd

# --- Updated PII Regexes ---
EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_RE = re.compile(r"(\+?\d{1,3}[\s-]?)?\d{6,14}")
# Add more regexes for other PII types (e.g., SSN, Credit Card)
SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
CREDIT_CARD_RE = re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b")

def mask_pii_text(s: str) -> str:
    """Masks PII within a single text string."""
    if pd.isna(s) or not isinstance(s, str):
        return s
    s = EMAIL_RE.sub("[EMAIL]", s)
    s = PHONE_RE.sub("[PHONE]", s)
    s = SSN_RE.sub("[SSN]", s)
    s = CREDIT_CARD_RE.sub("[CREDIT_CARD]", s)
    return s

def mask_pii_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Applies PII masking to all object/string columns in a DataFrame."""
    df_masked = df.copy()
    for col in df_masked.select_dtypes(include=['object']).columns:
        df_masked[col] = df_masked[col].apply(mask_pii_text)
    return df_masked