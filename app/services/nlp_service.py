# backend/app/services/nlp_service.py
from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0
from sentence_transformers import SentenceTransformer, util
import numpy as np

# Attempt to load a multilingual model; this may download on first run
try:
    MODEL = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
except Exception as e:
    print(f"Warning: Could not load sentence transformer model: {e}. Using fallback.")
    MODEL = None

def detect_language(text: str) -> str:
    """Detects the language of a text string."""
    try:
        return detect(text)
    except:
        return "unknown"

def embed_texts(texts: list[str]):
    """Generates embeddings for a list of texts."""
    if MODEL is None:
        # Fallback: use simple hash vectors (not semantically meaningful)
        return np.array([[hash(t) % 1000] for t in texts], dtype=float)
    return MODEL.encode(texts, convert_to_tensor=True)

def semantic_similarity(a: str, b: str) -> float:
    """Calculates semantic similarity between two strings."""
    if MODEL is None:
        # Fallback: simple string comparison
        return 1.0 if a.strip().lower() == b.strip().lower() else 0.0
    emb = embed_texts([a, b])
    # Ensure tensors are on CPU before converting to numpy
    score = float(util.cos_sim(emb[0], emb[1]).cpu().numpy())
    return score