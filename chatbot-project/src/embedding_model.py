"""
Embedding model management module.
Handles loading and caching of sentence transformer models for efficient reuse.
Uses singleton pattern to avoid loading models multiple times.
"""

from sentence_transformers import SentenceTransformer
from typing import Optional
import numpy as np

# Module-level cache for models (singleton pattern)
_embedding_model_cache: Optional[SentenceTransformer] = None
_cross_encoder_cache: Optional[object] = None


def get_embedding_model(model_name: str = None) -> SentenceTransformer:
    """
    Get or load the embedding model (singleton).
    
    Why all-mpnet-base-v2?
    - Higher quality embeddings (768 dimensions vs 384 for MiniLM)
    - Better performance on semantic similarity tasks
    - Trained on larger and more diverse datasets
    - Improved handling of domain-specific terminology
    
    Args:
        model_name: Name of the SentenceTransformer model to load
        
    Returns:
        Loaded SentenceTransformer model instance
    """
    global _embedding_model_cache
    
    # Import config here to avoid circular imports
    try:
        from .config import EMBEDDING_MODEL_NAME
    except ImportError:
        from config import EMBEDDING_MODEL_NAME
    
    if model_name is None:
        model_name = EMBEDDING_MODEL_NAME
    
    # Load model only once (singleton pattern)
    if _embedding_model_cache is None:
        print(f"Loading embedding model: {model_name}")
        _embedding_model_cache = SentenceTransformer(model_name)
        print(f"Model loaded successfully. Embedding dimension: {_embedding_model_cache.get_sentence_embedding_dimension()}")
    
    return _embedding_model_cache


def get_cross_encoder(model_name: str = None):
    """
    Get or load the cross-encoder model for re-ranking (singleton).
    
    Why use cross-encoder for re-ranking?
    - More accurate than bi-encoders for final ranking
    - Jointly encodes query+candidate for better similarity assessment
    - Used as second-stage after fast bi-encoder retrieval
    - Significantly improves precision of top results
    
    Args:
        model_name: Name of the cross-encoder model to load
        
    Returns:
        Loaded CrossEncoder model instance
    """
    global _cross_encoder_cache
    
    # Import config here to avoid circular imports
    try:
        from .config import CROSS_ENCODER_MODEL_NAME
    except ImportError:
        from config import CROSS_ENCODER_MODEL_NAME
    
    if model_name is None:
        model_name = CROSS_ENCODER_MODEL_NAME
    
    # Load model only once (singleton pattern)
    if _cross_encoder_cache is None:
        print(f"Loading cross-encoder model: {model_name}")
        from sentence_transformers import CrossEncoder
        _cross_encoder_cache = CrossEncoder(model_name)
        print("Cross-encoder loaded successfully.")
    
    return _cross_encoder_cache


def encode_texts(texts: list, model_name: str = None) -> np.ndarray:
    """
    Encode a list of texts into embeddings using the configured model.
    
    Args:
        texts: List of text strings to encode
        model_name: Optional model name (uses default if None)
        
    Returns:
        Numpy array of embeddings, shape (len(texts), embedding_dim)
    """
    model = get_embedding_model(model_name)
    return model.encode(texts, convert_to_numpy=True, show_progress_bar=False)


def encode_single_text(text: str, model_name: str = None) -> np.ndarray:
    """
    Encode a single text into an embedding.
    
    Args:
        text: Text string to encode
        model_name: Optional model name (uses default if None)
        
    Returns:
        Numpy array embedding, shape (embedding_dim,)
    """
    result = encode_texts([text], model_name)
    return result[0]
