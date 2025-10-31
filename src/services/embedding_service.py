# src/services/embedding_service.py
from sentence_transformers import SentenceTransformer
from src.config import settings

_model = None

def get_model():
    global _model
    if _model is None:
        print("Loading embedding model...")
        _model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _model

def get_embeddings(texts: list) -> list:
    model = get_model()
    return model.encode(texts, normalize_embeddings=True).tolist()