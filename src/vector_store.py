"""
Vector Store — FAISS-based vector storage for document embeddings.
Supports creation, saving, loading, and similarity search.
Includes batch processing with rate limiting for free-tier API keys.
"""

import os
import time
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from src.embeddings import get_embedding_model

VECTORSTORE_DIR = "vectorstore"

# Rate limit settings for free-tier Gemini API
BATCH_SIZE = 10          # Embed this many chunks per batch
DELAY_BETWEEN_BATCHES = 5  # Seconds to wait between batches
MAX_RETRIES = 5          # Max retries on rate limit errors


def create_vector_store(documents: list[Document], save_path: str = VECTORSTORE_DIR) -> FAISS:
    """
    Create a FAISS vector store from documents with rate-limiting.
    Processes in small batches to avoid hitting free-tier API limits.
    """
    if not documents:
        raise ValueError("❌ No documents provided to create vector store.")

    total = len(documents)
    print(f"🔄 Creating embeddings for {total} chunks (batch size: {BATCH_SIZE})...")
    embeddings = get_embedding_model()

    vector_store = None
    processed = 0

    for i in range(0, total, BATCH_SIZE):
        batch = documents[i:i + BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1
        total_batches = (total + BATCH_SIZE - 1) // BATCH_SIZE

        print(f"  📦 Batch {batch_num}/{total_batches} ({len(batch)} chunks)...", end=" ")

        # Retry logic with exponential backoff
        for attempt in range(MAX_RETRIES):
            try:
                if vector_store is None:
                    # First batch — create the FAISS index
                    vector_store = FAISS.from_documents(batch, embeddings)
                else:
                    # Subsequent batches — add to existing index
                    batch_store = FAISS.from_documents(batch, embeddings)
                    vector_store.merge_from(batch_store)

                processed += len(batch)
                print(f"✅ ({processed}/{total})")
                break

            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg or "rate" in error_msg.lower():
                    wait_time = DELAY_BETWEEN_BATCHES * (2 ** attempt)  # Exponential backoff
                    print(f"\n  ⏳ Rate limited! Waiting {wait_time}s (attempt {attempt + 1}/{MAX_RETRIES})...")
                    time.sleep(wait_time)
                elif "404" in error_msg:
                    print(f"\n  ❌ Model not found error: {error_msg}")
                    raise
                else:
                    if attempt < MAX_RETRIES - 1:
                        wait_time = DELAY_BETWEEN_BATCHES * (attempt + 1)
                        print(f"\n  ⚠️ Error: {error_msg[:100]}. Retrying in {wait_time}s...")
                        time.sleep(wait_time)
                    else:
                        print(f"\n  ❌ Failed after {MAX_RETRIES} attempts: {error_msg[:200]}")
                        raise

        # Delay between batches to respect rate limits
        if i + BATCH_SIZE < total:
            time.sleep(DELAY_BETWEEN_BATCHES)

    if vector_store is None:
        raise ValueError("❌ Failed to create vector store — no batches succeeded.")

    # Save to disk
    os.makedirs(save_path, exist_ok=True)
    vector_store.save_local(save_path)
    print(f"\n💾 Vector store saved to '{save_path}/'")
    print(f"✅ Total chunks embedded: {processed}/{total}")

    return vector_store


def load_vector_store(load_path: str = VECTORSTORE_DIR) -> FAISS | None:
    """
    Load a previously saved FAISS vector store from disk.
    """
    index_file = os.path.join(load_path, "index.faiss")

    if not os.path.exists(index_file):
        print(f"⚠️ No existing vector store found at '{load_path}/'")
        return None

    print(f"📂 Loading vector store from '{load_path}/'...")
    embeddings = get_embedding_model()
    vector_store = FAISS.load_local(
        load_path,
        embeddings,
        allow_dangerous_deserialization=True
    )
    print(f"✅ Vector store loaded successfully")

    return vector_store


def similarity_search(vector_store: FAISS, query: str, k: int = 4) -> list[Document]:
    """
    Search the vector store for documents similar to the query.
    """
    results = vector_store.similarity_search(query, k=k)
    return results
