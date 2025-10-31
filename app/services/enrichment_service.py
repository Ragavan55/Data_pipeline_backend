# backend/app/services/enrichment_service.py
import pandas as pd
import re
from typing import Dict, Any
from geopy.geocoders import Nominatim # Example for geocoding

# Example enrichment functions
def enrich_geo_data(df: pd.DataFrame, location_column: str) -> pd.DataFrame:
    """Enriches data with latitude/longitude based on a location column."""
    geolocator = Nominatim(user_agent="data_intelligence_platform")
    df['latitude'] = None
    df['longitude'] = None

    for index, row in df.iterrows():
        location = row[location_column]
        if pd.notna(location) and location.strip() != "":
            try:
                location_data = geolocator.geocode(location)
                if location_data:
                    df.at[index, 'latitude'] = location_data.latitude
                    df.at[index, 'longitude'] = location_data.longitude
            except Exception as e:
                print(f"Geocoding error for {location}: {e}")
                # Optionally, log to a file or database
    return df

def enrich_email_domain(df: pd.DataFrame, email_column: str) -> pd.DataFrame:
    """Adds a column with the domain extracted from an email column."""
    if email_column in df.columns:
        df['email_domain'] = df[email_column].apply(lambda x: re.split('@', x)[1] if pd.notna(x) and '@' in x else None)
    return df

def run_enrichment_pipeline(df: pd.DataFrame) -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Runs the full enrichment pipeline."""
    original_cols = set(df.columns)
    df_enriched = df.copy()

    # Example: Assume 'location' and 'email' columns exist
    # In a real system, you'd pass column names or detect them.
    if 'location' in df_enriched.columns:
        df_enriched = enrich_geo_data(df_enriched, 'location')
    if 'email' in df_enriched.columns:
        df_enriched = enrich_email_domain(df_enriched, 'email')

    new_cols = set(df_enriched.columns) - original_cols
    summary = {
        "enriched_columns": list(new_cols),
        "total_rows_enriched": len(df_enriched)
    }
    return df_enriched, summary