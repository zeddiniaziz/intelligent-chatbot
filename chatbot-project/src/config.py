"""
Configuration module for the chatbot system.
Centralizes all tunable parameters for easy experimentation and optimization.
"""

# ===========================
# EMBEDDING MODEL CONFIGURATION
# ===========================
# Using all-mpnet-base-v2 instead of all-MiniLM-L6-v2 for better semantic understanding
# all-mpnet-base-v2 has higher dimensionality (768 vs 384) and better performance
# on semantic similarity tasks, especially for domain-specific questions
EMBEDDING_MODEL_NAME = "sentence-transformers/all-mpnet-base-v2"

# Cross-encoder model for re-ranking top-K candidates
# Cross-encoders jointly encode query+candidate for more accurate similarity
CROSS_ENCODER_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# ===========================
# SEARCH CONFIGURATION
# ===========================
# Number of candidates to retrieve before re-ranking
# Higher K captures more potential matches but increases computation
TOP_K_CANDIDATES = 10

# Minimum score similarity to trust FAQ answer without LLM verification
# Lower threshold = more aggressive FAQ usage, higher = more LLM fallback
# Typical range: 0.5-0.7
SIMILARITY_THRESHOLD = 0.65

# After re-ranking, minimum score to use FAQ answer
# Re-ranker scores are different from cosine similarity
RERANKER_THRESHOLD = 0.7

# ===========================
# ISOLATION FOREST CONFIGURATION
# ===========================
# Contamination: expected proportion of outliers (out-of-domain queries)
# Higher contamination = more queries classified as general/out-of-domain
# Typical range: 0.1-0.3 for FAQ datasets
CONTAMINATION_RATE = 0.25

# Random state for reproducibility
RANDOM_STATE = 42

# ===========================
# LLM FALLBACK CONFIGURATION
# ===========================
# Enable/disable specific query detection for numeric/model questions
# These queries (prices, exact specs) should go to LLM even with good FAQ match
ENABLE_NUMERIC_DETECTION = True

# Enable/disable anomaly detection via Isolation Forest
# Helps catch out-of-domain questions
ENABLE_ANOMALY_DETECTION = True

# ===========================
# FILE PATHS
# ===========================
import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data paths
KNOWLEDGE_BASE_PATH = os.path.join(BASE_DIR, "..", "data", "knowledge_base.csv")
INTERACTION_LOG_PATH = os.path.join(BASE_DIR, "..", "data", "interaction_log.csv")

# Model paths
MODELS_DIR = os.path.join(BASE_DIR, "..", "models")
ISOLATION_FOREST_PATH = os.path.join(MODELS_DIR, "isolation_forest_emb.pkl")
EMBEDDINGS_CACHE_PATH = os.path.join(MODELS_DIR, "kb_embeddings_cache.pkl")
