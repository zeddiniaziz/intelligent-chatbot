"""
Enhanced semantic search engine with top-K retrieval and re-ranking.

Key improvements:
1. Retrieves top-K candidates (not just top-1) for better recall
2. Uses cross-encoder re-ranking for more accurate final selection
3. Returns detailed results with both initial and re-ranked scores
4. Supports configurable thresholds for FAQ vs LLM routing

Why top-K + re-ranking?
- Bi-encoders (like all-mpnet) are fast but sometimes miss nuances
- Retrieving K candidates increases chance of finding best match
- Cross-encoder re-ranks these K with better accuracy (but slower)
- This two-stage approach balances speed and accuracy
"""

import pandas as pd
import pickle
import os
import numpy as np
from typing import List, Tuple, Dict, Any
from sklearn.metrics.pairwise import cosine_similarity

# Import new modules
try:
    from .config import (
        KNOWLEDGE_BASE_PATH,
        ISOLATION_FOREST_PATH,
        EMBEDDINGS_CACHE_PATH,
        TOP_K_CANDIDATES,
        SIMILARITY_THRESHOLD,
        RERANKER_THRESHOLD
    )
    from .embedding_model import get_embedding_model, get_cross_encoder, encode_texts
except ImportError:
    from config import (
        KNOWLEDGE_BASE_PATH,
        ISOLATION_FOREST_PATH,
        EMBEDDINGS_CACHE_PATH,
        TOP_K_CANDIDATES,
        SIMILARITY_THRESHOLD,
        RERANKER_THRESHOLD
    )
    from embedding_model import get_embedding_model, get_cross_encoder, encode_texts


class SemanticSearchEngine:
    """
    Semantic search engine with top-K retrieval and cross-encoder re-ranking.
    """
    
    def __init__(self):
        """Initialize search engine, load models and precompute embeddings."""
        print("Initializing Semantic Search Engine...")
        
        # Load Isolation Forest and embedding model
        print(f"Loading Isolation Forest from: {ISOLATION_FOREST_PATH}")
        with open(ISOLATION_FOREST_PATH, 'rb') as f:
            self.iso_forest, self.embedding_model = pickle.load(f)
        
        # Load knowledge base
        print(f"Loading knowledge base from: {KNOWLEDGE_BASE_PATH}")
        self.df = pd.read_csv(KNOWLEDGE_BASE_PATH)
        self.df['question'] = self.df['question'].fillna('').astype(str)
        self.df['answer'] = self.df['answer'].fillna('').astype(str)
        
        # Precompute embeddings (cache for efficiency)
        self._load_or_compute_embeddings()
        
        # Load cross-encoder for re-ranking
        self.cross_encoder = get_cross_encoder()
        
        print(f"✓ Search engine ready with {len(self.df)} FAQ entries")
    
    def _load_or_compute_embeddings(self):
        """Load cached embeddings or compute them if not available."""
        if os.path.exists(EMBEDDINGS_CACHE_PATH):
            print(f"Loading cached embeddings from: {EMBEDDINGS_CACHE_PATH}")
            with open(EMBEDDINGS_CACHE_PATH, 'rb') as f:
                self.kb_embeddings = pickle.load(f)
        else:
            print("Computing embeddings for knowledge base...")
            questions = self.df['question'].tolist()
            self.kb_embeddings = encode_texts(questions)
            
            # Cache for future use
            os.makedirs(os.path.dirname(EMBEDDINGS_CACHE_PATH), exist_ok=True)
            with open(EMBEDDINGS_CACHE_PATH, 'wb') as f:
                pickle.dump(self.kb_embeddings, f)
            print(f"✓ Embeddings cached to: {EMBEDDINGS_CACHE_PATH}")
    
    def search_top_k(self, query: str, k: int = None) -> List[Dict[str, Any]]:
        """
        Search for top-K most similar FAQ entries using cosine similarity.
        
        Args:
            query: User's question
            k: Number of candidates to retrieve (default from config)
            
        Returns:
            List of dicts with keys: idx, question, answer, cosine_score
        """
        if k is None:
            k = TOP_K_CANDIDATES
        
        # Encode query
        query_emb = encode_texts([query])
        
        # Compute cosine similarities
        similarities = cosine_similarity(query_emb, self.kb_embeddings)[0]
        
        # Get top-K indices
        top_k_indices = np.argsort(similarities)[-k:][::-1]
        
        # Build result list
        results = []
        for idx in top_k_indices:
            results.append({
                'idx': int(idx),
                'question': self.df.iloc[idx]['question'],
                'answer': self.df.iloc[idx]['answer'],
                'cosine_score': float(similarities[idx])
            })
        
        return results
    
    def rerank_with_cross_encoder(self, query: str, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Re-rank candidates using cross-encoder for more accurate scoring.
        
        Why cross-encoder?
        - Jointly encodes query + candidate (vs separate encoding in bi-encoder)
        - More computation but significantly better accuracy
        - Used only on top-K candidates (not entire KB) for efficiency
        
        Args:
            query: User's question
            candidates: List of candidate results from search_top_k
            
        Returns:
            Re-ranked list of candidates with added 'rerank_score' field
        """
        if not candidates:
            return candidates
        
        # Prepare query-candidate pairs
        pairs = [[query, c['question']] for c in candidates]
        
        # Get cross-encoder scores
        rerank_scores = self.cross_encoder.predict(pairs)
        
        # Add scores to candidates
        for i, candidate in enumerate(candidates):
            candidate['rerank_score'] = float(rerank_scores[i])
        
        # Sort by re-rank score (descending)
        candidates_sorted = sorted(candidates, key=lambda x: x['rerank_score'], reverse=True)
        
        return candidates_sorted
    
    def search_and_rerank(self, query: str, k: int = None) -> Dict[str, Any]:
        """
        Complete search pipeline: top-K retrieval + cross-encoder re-ranking.
        
        Args:
            query: User's question
            k: Number of candidates to retrieve
            
        Returns:
            Dict with:
            - best_match: Top result after re-ranking
            - all_candidates: All K candidates with scores
            - cosine_score: Best cosine similarity
            - rerank_score: Best re-rank score
        """
        # Stage 1: Retrieve top-K with bi-encoder (fast)
        candidates = self.search_top_k(query, k)
        
        if not candidates:
            return {
                'best_match': None,
                'all_candidates': [],
                'cosine_score': 0.0,
                'rerank_score': 0.0
            }
        
        # Stage 2: Re-rank with cross-encoder (accurate)
        candidates_reranked = self.rerank_with_cross_encoder(query, candidates)
        
        # Best match is top result after re-ranking
        best_match = candidates_reranked[0]
        
        return {
            'best_match': best_match,
            'all_candidates': candidates_reranked,
            'cosine_score': best_match['cosine_score'],
            'rerank_score': best_match['rerank_score']
        }
    
    def classify_query(self, query: str) -> str:
        """
        Classify query as 'in-domain' or 'out-of-domain' using Isolation Forest.
        
        Args:
            query: User's question
            
        Returns:
            'in-domain' if query fits FAQ distribution, 'out-of-domain' otherwise
        """
        query_emb = encode_texts([query])
        prediction = self.iso_forest.predict(query_emb)
        return "in-domain" if prediction[0] == 1 else "out-of-domain"


# Module-level singleton instance
_search_engine_instance = None


def get_search_engine() -> SemanticSearchEngine:
    """Get or create singleton SemanticSearchEngine instance."""
    global _search_engine_instance
    if _search_engine_instance is None:
        _search_engine_instance = SemanticSearchEngine()
    return _search_engine_instance


# Legacy compatibility functions
def search_database(query: str, top_k: int = 1) -> Tuple[str, float]:
    """
    Legacy function for backwards compatibility.
    Returns (answer, similarity_score) of best match.
    
    NOTE: This uses only cosine similarity, not re-ranking.
    For better results, use get_search_engine().search_and_rerank()
    """
    engine = get_search_engine()
    candidates = engine.search_top_k(query, k=top_k)
    
    if not candidates:
        return "", 0.0
    
    best = candidates[0]
    return best['answer'], best['cosine_score']


def classify_request(text: str) -> str:
    """
    Legacy function for backwards compatibility.
    Returns 'specific' if in-domain, 'general' if out-of-domain.
    """
    engine = get_search_engine()
    classification = engine.classify_query(text)
    return "specific" if classification == "in-domain" else "general"
