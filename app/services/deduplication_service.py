# backend/app/services/deduplication_service.py
import pandas as pd
from sentence_transformers import SentenceTransformer, util
import numpy as np
from typing import Dict, Any

# Load model for embeddings
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
try:
    MODEL = SentenceTransformer(MODEL_NAME)
except Exception as e:
    print(f"Error loading sentence transformer model: {e}")
    MODEL = None

def find_duplicates(df: pd.DataFrame, text_columns: list[str], threshold: float = 0.8) -> list[tuple[int, int]]:
    """
    Finds duplicate rows based on semantic similarity of text columns.
    Returns a list of tuples (index1, index2) representing duplicate pairs.
    """
    if not text_columns or MODEL is None:
        return []

    # Combine text from specified columns for each row
    combined_text = df[text_columns].apply(lambda x: ' '.join(x.astype(str)), axis=1)

    # Generate embeddings
    embeddings = MODEL.encode(combined_text.tolist(), convert_to_tensor=True)

    # Compute similarity matrix
    cosine_scores = util.cos_sim(embeddings, embeddings)

    # Find pairs above threshold (excluding self-similarity)
    duplicate_pairs = []
    for i in range(len(cosine_scores)):
        for j in range(i + 1, len(cosine_scores)):
            if cosine_scores[i][j] > threshold:
                duplicate_pairs.append((i, j))

    return duplicate_pairs

def merge_duplicates(df: pd.DataFrame, duplicate_pairs: list[tuple[int, int]]) -> pd.DataFrame:
    """
    Merges duplicate rows. This is a simple example keeping the first occurrence.
    A more sophisticated merge strategy might be needed.
    """
    indices_to_drop = set()
    for i, j in duplicate_pairs:
        indices_to_drop.add(j) # Keep 'i', drop 'j'
    df_deduplicated = df.drop(index=list(indices_to_drop)).reset_index(drop=True)
    return df_deduplicated

def run_deduplication_pipeline(df: pd.DataFrame, text_columns: list[str]) -> tuple[pd.DataFrame, Dict[str, Any]]:
    """Runs the full deduplication pipeline."""
    original_count = len(df)
    duplicate_pairs = find_duplicates(df, text_columns)
    df_deduplicated = merge_duplicates(df, duplicate_pairs)
    final_count = len(df_deduplicated)

    summary = {
        "original_rows": original_count,
        "duplicates_found": len(duplicate_pairs),
        "final_rows": final_count,
        "merged_count": original_count - final_count
    }
    return df_deduplicated, summary