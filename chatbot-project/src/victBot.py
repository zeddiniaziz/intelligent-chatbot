"""
Enhanced Chatbot with intelligent routing between FAQ and LLM.

Decision Logic:
1. Check if query is numeric/specific (prices, models, specs) → Use LLM
2. Check if query is out-of-domain via Isolation Forest → Use LLM
3. Search FAQ with top-K + re-ranking
4. If re-rank score is high enough → Use FAQ answer
5. Otherwise → Use LLM (optionally augmented with FAQ context)

Why this approach improves accuracy:
- Numeric queries get fresh, precise info from LLM
- Out-of-domain queries don't return irrelevant FAQ matches
- Re-ranking ensures we pick the best FAQ match from top-K
- Clear thresholds make the system tunable and transparent
"""

try:
    # Try relative imports first (when used as a package)
    from .llm_handler import ask_llm
    from .search_engine import get_search_engine
    from .query_analyzer import get_query_analyzer
    from .config import (
        SIMILARITY_THRESHOLD,
        RERANKER_THRESHOLD,
        ENABLE_NUMERIC_DETECTION,
        ENABLE_ANOMALY_DETECTION
    )
except ImportError:
    # Fallback to absolute imports (when run directly)
    from llm_handler import ask_llm
    from search_engine import get_search_engine
    from query_analyzer import get_query_analyzer
    from config import (
        SIMILARITY_THRESHOLD,
        RERANKER_THRESHOLD,
        ENABLE_NUMERIC_DETECTION,
        ENABLE_ANOMALY_DETECTION
    )


class Chatbot:
    """
    Enhanced chatbot with intelligent FAQ/LLM routing.
    """
    
    def __init__(
        self,
        similarity_threshold: float = None,
        reranker_threshold: float = None,
        enable_numeric_detection: bool = None,
        enable_anomaly_detection: bool = None
    ):
        """
        Initialize the chatbot with configurable parameters.
        
        Args:
            similarity_threshold: Min cosine similarity to consider FAQ (default from config)
            reranker_threshold: Min re-rank score to use FAQ answer (default from config)
            enable_numeric_detection: Enable detection of numeric/specific queries
            enable_anomaly_detection: Enable Isolation Forest anomaly detection
        """
        # Use config defaults if not specified
        self.similarity_threshold = similarity_threshold or SIMILARITY_THRESHOLD
        self.reranker_threshold = reranker_threshold or RERANKER_THRESHOLD
        self.enable_numeric_detection = (
            enable_numeric_detection if enable_numeric_detection is not None
            else ENABLE_NUMERIC_DETECTION
        )
        self.enable_anomaly_detection = (
            enable_anomaly_detection if enable_anomaly_detection is not None
            else ENABLE_ANOMALY_DETECTION
        )
        
        # Initialize components (lazy loading)
        self._search_engine = None
        self._query_analyzer = None
        
        print(f"Chatbot initialized with:")
        print(f"  - Similarity threshold: {self.similarity_threshold}")
        print(f"  - Re-ranker threshold: {self.reranker_threshold}")
        print(f"  - Numeric detection: {self.enable_numeric_detection}")
        print(f"  - Anomaly detection: {self.enable_anomaly_detection}")
    
    @property
    def search_engine(self):
        """Lazy-load search engine."""
        if self._search_engine is None:
            self._search_engine = get_search_engine()
        return self._search_engine
    
    @property
    def query_analyzer(self):
        """Lazy-load query analyzer."""
        if self._query_analyzer is None:
            self._query_analyzer = get_query_analyzer()
        return self._query_analyzer
    
    def should_use_llm(
        self,
        query: str,
        classification: str,
        rerank_score: float,
        is_numeric_specific: bool
    ) -> tuple[bool, str]:
        """
        Decide whether to use LLM based on multiple factors.
        
        Args:
            query: User's input
            classification: 'in-domain' or 'out-of-domain' from Isolation Forest
            rerank_score: Re-ranking score from cross-encoder
            is_numeric_specific: Whether query is numeric/specific from analyzer
            
        Returns:
            (should_use_llm: bool, reason: str)
        """
        reasons = []
        
        # Check 1: Numeric/specific query (prices, models, specs)
        if self.enable_numeric_detection and is_numeric_specific:
            reasons.append("numeric/specific query detected")
        
        # Check 2: Out-of-domain query
        if self.enable_anomaly_detection and classification == "out-of-domain":
            reasons.append("query classified as out-of-domain")
        
        # Check 3: Low re-ranking score
        if rerank_score < self.reranker_threshold:
            reasons.append(f"re-rank score ({rerank_score:.3f}) below threshold ({self.reranker_threshold})")
        
        # Use LLM if any reason applies
        should_use = len(reasons) > 0
        reason = "; ".join(reasons) if reasons else "FAQ match is strong enough"
        
        return should_use, reason
    
    def get_response(self, user_input: str, verbose: bool = False) -> str:
        """
        Get response for user input with intelligent routing.
        
        Process:
        1. Analyze query for numeric/specific patterns
        2. Classify query with Isolation Forest
        3. Search FAQ with top-K + re-ranking
        4. Decide between FAQ and LLM based on scores and analysis
        5. Return appropriate answer
        
        Args:
            user_input: The user's query/question
            verbose: If True, print decision-making process
            
        Returns:
            The chatbot's response (from FAQ or LLM)
        """
        if verbose:
            print("\n" + "=" * 60)
            print(f"Query: {user_input}")
            print("=" * 60)
        
        # Step 1: Check if query is numeric/specific
        is_numeric_specific = False
        if self.enable_numeric_detection:
            analysis = self.query_analyzer.is_numeric_specific_query(user_input)
            is_numeric_specific = analysis['is_specific']
            if verbose and is_numeric_specific:
                print(f"[Numeric Detection] {analysis['reason']}")
                print(f"  Matched patterns: {analysis['matched_patterns']}")
        
        # Step 2: Classify query (in-domain vs out-of-domain)
        classification = "in-domain"
        if self.enable_anomaly_detection:
            classification = self.search_engine.classify_query(user_input)
            if verbose:
                print(f"[Classification] {classification}")
        
        # Step 3: Search FAQ with top-K + re-ranking
        search_result = self.search_engine.search_and_rerank(user_input)
        best_match = search_result['best_match']
        
        if verbose and best_match:
            print(f"\n[Search Results]")
            print(f"  Best match: {best_match['question']}")
            print(f"  Cosine score: {best_match['cosine_score']:.3f}")
            print(f"  Re-rank score: {best_match['rerank_score']:.3f}")
        
        # Step 4: Decide between FAQ and LLM
        rerank_score = search_result['rerank_score']
        should_use_llm, reason = self.should_use_llm(
            user_input,
            classification,
            rerank_score,
            is_numeric_specific
        )
        
        if verbose:
            print(f"\n[Decision] Use {'LLM' if should_use_llm else 'FAQ'}")
            print(f"  Reason: {reason}")
        
        # Step 5: Generate response
        if should_use_llm:
            # Use LLM (optionally provide FAQ context if score is moderate)
            llm_response = ask_llm(user_input)
            
            # If FAQ match is decent but below threshold, mention it as additional context
            if best_match and rerank_score >= 0.5:
                response = llm_response
                if verbose:
                    response += f"\n\n[Note: Related FAQ found with score {rerank_score:.2f}]"
            else:
                response = llm_response
        else:
            # Use FAQ answer
            response = best_match['answer']
            if verbose:
                response += f"\n\n[Source: FAQ, confidence: {rerank_score:.2f}]"
        
        if verbose:
            print("=" * 60)
        
        return response
    
    def get_response_with_details(self, user_input: str) -> dict:
        """
        Get response with full decision details (for debugging/analysis).
        
        Returns:
            Dict with keys: response, source (FAQ/LLM), scores, reasons, etc.
        """
        # Run analysis
        analysis = self.query_analyzer.is_numeric_specific_query(user_input) if self.enable_numeric_detection else {}
        classification = self.search_engine.classify_query(user_input) if self.enable_anomaly_detection else "in-domain"
        search_result = self.search_engine.search_and_rerank(user_input)
        
        # Make decision
        rerank_score = search_result['rerank_score']
        is_numeric_specific = analysis.get('is_specific', False)
        should_use_llm, reason = self.should_use_llm(
            user_input,
            classification,
            rerank_score,
            is_numeric_specific
        )
        
        # Generate response
        if should_use_llm:
            response = ask_llm(user_input)
            source = "LLM"
        else:
            response = search_result['best_match']['answer']
            source = "FAQ"
        
        return {
            'response': response,
            'source': source,
            'classification': classification,
            'is_numeric_specific': is_numeric_specific,
            'numeric_analysis': analysis,
            'best_match': search_result['best_match'],
            'all_candidates': search_result['all_candidates'],
            'cosine_score': search_result['cosine_score'],
            'rerank_score': search_result['rerank_score'],
            'decision_reason': reason
        }
