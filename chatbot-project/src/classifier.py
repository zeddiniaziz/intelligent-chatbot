"""
Classifier training script with improved embedding model.
Trains Isolation Forest on FAQ embeddings to detect out-of-domain queries.

Why Isolation Forest?
- Unsupervised anomaly detection (no need for labeled out-of-domain examples)
- Works well with high-dimensional embeddings
- Identifies queries that don't fit FAQ distribution (general or off-topic questions)
- Helps route unusual queries to LLM for better handling

Changes from original:
- Uses all-mpnet-base-v2 for better embeddings (768-dim vs 384-dim)
- Configurable contamination rate from config.py
- Better model organization and error handling
"""

import pandas as pd
from sklearn.ensemble import IsolationForest
import pickle
import os

# Import new modules
try:
    from .config import (
        KNOWLEDGE_BASE_PATH,
        ISOLATION_FOREST_PATH,
        CONTAMINATION_RATE,
        RANDOM_STATE
    )
    from .embedding_model import get_embedding_model, encode_texts
except ImportError:
    # Fallback for running as script
    from config import (
        KNOWLEDGE_BASE_PATH,
        ISOLATION_FOREST_PATH,
        CONTAMINATION_RATE,
        RANDOM_STATE
    )
    from embedding_model import get_embedding_model, encode_texts


def train_isolation_forest():
    """
    Train Isolation Forest on FAQ question embeddings.
    
    The model learns the distribution of in-domain (automotive FAQ) questions.
    Queries that fall outside this distribution are flagged as anomalies (out-of-domain).
    """
    print("=" * 60)
    print("Training Isolation Forest Classifier")
    print("=" * 60)
    
    # Load knowledge base
    print(f"\n1. Loading knowledge base from: {KNOWLEDGE_BASE_PATH}")
    df = pd.read_csv(KNOWLEDGE_BASE_PATH)
    df['question'] = df['question'].fillna('').astype(str)
    print(f"   Loaded {len(df)} FAQ entries")
    
    # Load embedding model (uses improved all-mpnet-base-v2)
    print(f"\n2. Loading embedding model...")
    model = get_embedding_model()
    
    # Encode all questions with better embeddings
    print(f"\n3. Encoding {len(df)} questions...")
    questions = df['question'].tolist()
    embeddings_matrix = encode_texts(questions)
    print(f"   Embeddings shape: {embeddings_matrix.shape}")
    
    # Train Isolation Forest
    print(f"\n4. Training Isolation Forest")
    print(f"   Contamination rate: {CONTAMINATION_RATE}")
    print(f"   Random state: {RANDOM_STATE}")
    iso_forest = IsolationForest(
        contamination=CONTAMINATION_RATE,
        random_state=RANDOM_STATE,
        n_jobs=-1  # Use all CPU cores
    )
    iso_forest.fit(embeddings_matrix)
    
    # Save both model and transformer
    print(f"\n5. Saving model to: {ISOLATION_FOREST_PATH}")
    os.makedirs(os.path.dirname(ISOLATION_FOREST_PATH), exist_ok=True)
    with open(ISOLATION_FOREST_PATH, 'wb') as f:
        pickle.dump((iso_forest, model), f)
    
    print("\n" + "=" * 60)
    print("✓ Isolation Forest trained and saved successfully!")
    print("=" * 60)
    
    # Test with a few samples
    print("\n6. Testing classifier with sample queries:")
    test_queries = [
        "How often should I service my car?",  # In-domain
        "What's the weather today?",  # Out-of-domain
        "Tell me a joke",  # Out-of-domain
        "Do you accept trade-ins?"  # In-domain
    ]
    
    for query in test_queries:
        query_emb = encode_texts([query])
        prediction = iso_forest.predict(query_emb)
        label = "IN-DOMAIN" if prediction[0] == 1 else "OUT-OF-DOMAIN"
        print(f"   '{query}' → {label}")


if __name__ == "__main__":
    train_isolation_forest()
