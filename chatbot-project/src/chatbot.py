"""
Legacy chatbot module - kept for backward compatibility.
New code should use victBot.py instead.
"""

try:
    from .search_engine import search_database, classify_request
    from .llm_api import ask_llm
except ImportError:
    from search_engine import search_database, classify_request
    from llm_api import ask_llm


def should_fallback(similarity: float, threshold: float = 0.55) -> bool:
    """Decide whether to fallback to the LLM.

    - If similarity is below `threshold`, consider the CSV result unreliable.
    - The threshold can be tuned (0.5-0.7 typical).
    """
    return similarity < threshold


# Legacy interactive mode (if run directly)
if __name__ == "__main__":
    while True:
        user_input = input("You: ")
        if user_input.lower() == "quit":
            break

        csv_answer, sim = search_database(user_input)

        # Use classifier to detect anomalous/general queries (optional)
        classification = classify_request(user_input)

        # If CSV match is weak or classifier says it's general, ask the LLM
        if should_fallback(similarity=sim) or classification == "general":
            answer = ask_llm(user_input)
            # Optionally, include the CSV answer when similarity is moderate
            if csv_answer and sim >= 0.4:
                answer = f"(From LLM) {answer}\n\n(Closest KB match — score {sim:.2f}): {csv_answer}"
        else:
            answer = csv_answer

        print("Bot:", answer)
