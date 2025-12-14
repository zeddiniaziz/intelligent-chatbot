"""
Compatibility wrapper so modules importing `llm_api` find `ask_llm`.

This mirrors the expected module name used by `src/chatbot.py`.
"""
try:
    # Try relative imports first (when used as a package)
    from .llm_handler import ask_llm  # type: ignore
except ImportError:
    # Fallback to absolute imports (when run directly)
    from llm_handler import ask_llm  # type: ignore

__all__ = ["ask_llm"]
