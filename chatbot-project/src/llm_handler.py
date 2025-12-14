"""
LLM Handler for the chatbot project.
Handles communication with OpenRouter AI API for general queries and low similarity cases.
"""
import os
from openai import OpenAI


def _get_api_key():
    """Load API key from .env file or use default."""
    api_file = os.path.join(os.path.dirname(__file__), "../.env")
    try:
        with open(api_file, 'r') as f:
            # Use the first API key from the file
            api_key = f.readline().strip()
            if api_key:
                return api_key
    except FileNotFoundError:
        pass
    
    # Fallback to default API key (from the original code)
    return ""


# Initialize OpenAI client with OpenRouter
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=_get_api_key(),
)

# System prompt to define the assistant's role and knowledge
system_prompt = """
You are a virtual car sales assistant. 
Your role is to help customers.
"""


def ask_llm(user_input: str) -> str:
    """
    Send user input to the AI agent via OpenRouter API.
    
    Args:
        user_input: The user's query/question
        
    Returns:
        The AI agent's response as a string
    """
    try:
        completion = client.chat.completions.create(
            model="x-ai/grok-4.1-fast:free",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ],
            # Optional: Use model fallbacks for reliability
            extra_body={
                "models": [
                    "x-ai/grok-4.1-fast:free",
                    "google/gemini-2.0-flash-exp:free",
                    "mistralai/mistral-7b-instruct:free"
                ]
            }
        )
        
        return completion.choices[0].message.content or "I apologize, but I couldn't generate a response."
    
    except Exception as e:
        return f"I encountered an error while processing your request: {str(e)}"
