"""
Query analyzer module for detecting specific/numeric automotive queries.
These queries should be routed to LLM even if there's a decent FAQ match,
because they require precise, up-to-date information.
"""

import re
from typing import Dict, Any


class QueryAnalyzer:
    """
    Analyzes user queries to detect numeric/specific automotive questions
    that should bypass FAQ matching and go directly to LLM.
    
    Why detect numeric queries?
    - Prices, model years, and exact specifications change frequently
    - FAQ answers may be outdated or too general
    - Users expect precise, current information for these queries
    - LLM can provide more contextual and accurate responses
    """
    
    def __init__(self):
        """Initialize regex patterns for automotive-specific detection."""
        
        # Pattern for prices: $, USD, cost, price + numbers
        self.price_pattern = re.compile(
            r'(\$\d+|price|cost|how much|budget|\d+\s*(dollars?|USD|k\b|thousand))',
            re.IGNORECASE
        )
        
        # Pattern for model years: 4-digit years, especially near current year
        self.year_pattern = re.compile(
            r'\b(19[89]\d|20[0-2]\d)\b'  # Years from 1980-2029
        )
        
        # Pattern for engine sizes: 1.6, 2.0L, V6, V8, etc.
        self.engine_pattern = re.compile(
            r'\b(\d+\.\d+\s*L?|\d+L|V\d+|turbo|supercharged?|hp|horsepower|\d+\s*cc)\b',
            re.IGNORECASE
        )
        
        # Pattern for specific car models (common brands + model numbers/names)
        # This catches things like "BMW 3 Series", "Toyota Camry 2024", "Model S", etc.
        self.model_pattern = re.compile(
            r'\b(toyota|honda|ford|chevrolet|bmw|mercedes|audi|nissan|hyundai|'
            r'kia|mazda|volkswagen|subaru|lexus|tesla|porsche|ferrari|lamborghini|'
            r'jeep|ram|gmc|cadillac|volvo|jaguar|land rover|mini|fiat|alfa romeo|'
            r'genesis|infiniti|acura|buick|dodge|chrysler|lincoln)\s+'
            r'[a-z0-9\-]+',
            re.IGNORECASE
        )
        
        # Pattern for technical specifications
        self.spec_pattern = re.compile(
            r'\b(mpg|fuel economy|acceleration|0-60|top speed|towing capacity|'
            r'cargo space|seating capacity|dimensions|wheelbase|ground clearance|'
            r'transmission|drivetrain|AWD|4WD|FWD|RWD)\b',
            re.IGNORECASE
        )
        
        # Pattern for availability and inventory questions
        self.availability_pattern = re.compile(
            r'\b(available|in stock|inventory|on sale|for sale|buy now|purchase|'
            r'delivery|when can I get)\b',
            re.IGNORECASE
        )
    
    def is_numeric_specific_query(self, query: str) -> Dict[str, Any]:
        """
        Analyze query to determine if it's numeric/specific.
        
        Returns a dict with:
        - is_specific: bool indicating if query is specific/numeric
        - reason: string explaining why (for logging/debugging)
        - matched_patterns: list of pattern types that matched
        
        Args:
            query: User's input query
            
        Returns:
            Dictionary with analysis results
        """
        matched_patterns = []
        reasons = []
        
        # Check each pattern
        if self.price_pattern.search(query):
            matched_patterns.append("price")
            reasons.append("contains price/cost information")
        
        if self.year_pattern.search(query):
            matched_patterns.append("year")
            reasons.append("mentions specific model year")
        
        if self.engine_pattern.search(query):
            matched_patterns.append("engine")
            reasons.append("asks about engine specifications")
        
        if self.model_pattern.search(query):
            matched_patterns.append("model")
            reasons.append("references specific car model")
        
        if self.spec_pattern.search(query):
            matched_patterns.append("specs")
            reasons.append("requests technical specifications")
        
        if self.availability_pattern.search(query):
            matched_patterns.append("availability")
            reasons.append("asks about availability/inventory")
        
        # Query is specific if it matches 2+ patterns or contains model+any other pattern
        is_specific = (
            len(matched_patterns) >= 2 or
            ("model" in matched_patterns and len(matched_patterns) >= 1)
        )
        
        reason = "; ".join(reasons) if reasons else "no specific patterns detected"
        
        return {
            "is_specific": is_specific,
            "reason": reason,
            "matched_patterns": matched_patterns,
            "query": query
        }
    
    def should_use_llm(self, query: str) -> bool:
        """
        Simplified check: should this query go directly to LLM?
        
        Args:
            query: User's input query
            
        Returns:
            True if query should use LLM, False otherwise
        """
        result = self.is_numeric_specific_query(query)
        return result["is_specific"]


# Module-level singleton instance
_analyzer_instance = None


def get_query_analyzer() -> QueryAnalyzer:
    """Get or create singleton QueryAnalyzer instance."""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = QueryAnalyzer()
    return _analyzer_instance
