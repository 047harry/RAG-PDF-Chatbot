"""
Embeddings — Open Source Local Embeddings (HuggingFace)
"""

from langchain_huggingface import HuggingFaceEmbeddings

def get_embedding_model() -> HuggingFaceEmbeddings:
    """
    Initialize and return a lightweight local embedding model.
    'all-MiniLM-L6-v2' is fast, accurate, and completely free.
    It runs entirely on your local machine (no API limits).
    """
    print("🧠 Loading local embedding model (all-MiniLM-L6-v2)...")
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    return embeddings
