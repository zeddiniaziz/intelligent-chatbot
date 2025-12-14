"""
FastAPI server for the automotive chatbot.
Provides REST API endpoints for the React frontend to interact with the chatbot.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.victBot import Chatbot

# Initialize FastAPI app
app = FastAPI(
    title="AutoBot API",
    description="AI-powered automotive chatbot API",
    version="2.0.0"
)

# Configure CORS to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default port
        "http://localhost:3000",  # Alternative React port
        "http://localhost:8080",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize chatbot instance
print("Initializing chatbot...")
try:
    chatbot = Chatbot()
    print("✓ Chatbot initialized successfully!")
except Exception as e:
    print(f"✗ Error initializing chatbot: {e}")
    chatbot = None


# Request/Response models
class ChatRequest(BaseModel):
    message: str
    verbose: Optional[bool] = False


class ChatResponse(BaseModel):
    response: str
    source: Optional[str] = None  # 'FAQ' or 'LLM'
    details: Optional[Dict[str, Any]] = None


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "AutoBot API",
        "version": "2.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "chatbot_ready": chatbot is not None
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process a chat message and return the chatbot's response.
    
    Args:
        request: ChatRequest with message and optional verbose flag
        
    Returns:
        ChatResponse with the bot's response and metadata
    """
    if chatbot is None:
        raise HTTPException(
            status_code=503,
            detail="Chatbot not initialized. Please train the classifier first."
        )
    
    try:
        if request.verbose:
            # Get detailed response with decision info
            details = chatbot.get_response_with_details(request.message)
            return ChatResponse(
                response=details['response'],
                source=details['source'],
                details={
                    'classification': details['classification'],
                    'is_numeric_specific': details['is_numeric_specific'],
                    'rerank_score': details['rerank_score'],
                    'decision_reason': details['decision_reason']
                }
            )
        else:
            # Get simple response
            response = chatbot.get_response(request.message, verbose=False)
            return ChatResponse(
                response=response
            )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing message: {str(e)}"
        )


@app.get("/api/config")
async def get_config():
    """Get current chatbot configuration."""
    if chatbot is None:
        raise HTTPException(status_code=503, detail="Chatbot not initialized")
    
    return {
        "similarity_threshold": chatbot.similarity_threshold,
        "reranker_threshold": chatbot.reranker_threshold,
        "numeric_detection_enabled": chatbot.enable_numeric_detection,
        "anomaly_detection_enabled": chatbot.enable_anomaly_detection
    }


if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "=" * 60)
    print("Starting AutoBot API Server")
    print("=" * 60)
    print("\nAPI will be available at:")
    print("  - Local:   http://localhost:8000")
    print("  - Docs:    http://localhost:8000/docs")
    print("  - ReDoc:   http://localhost:8000/redoc")
    print("\n" + "=" * 60 + "\n")
    
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
