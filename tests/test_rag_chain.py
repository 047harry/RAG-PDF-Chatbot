"""
Tests for RAG Chain module.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.prompts import SYSTEM_PROMPT, format_context
from langchain_core.documents import Document


def test_system_prompt_contains_guardrails():
    """Verify system prompt has key guardrail keywords."""
    assert "ONLY use the provided context" in SYSTEM_PROMPT
    assert "cite your sources" in SYSTEM_PROMPT.lower() or "cite" in SYSTEM_PROMPT.lower()
    assert "hallucin" in SYSTEM_PROMPT.lower() or "outside" in SYSTEM_PROMPT.lower()
    print("✅ System prompt contains proper guardrails")


def test_format_context():
    """Test context formatting with source metadata."""
    docs = [
        Document(
            page_content="ETL stands for Extract, Transform, Load.",
            metadata={"source": "de_book_1.pdf", "page": 42}
        ),
        Document(
            page_content="Data warehouses store historical data.",
            metadata={"source": "de_book_2.pdf", "page": 15}
        ),
    ]

    context = format_context(docs)
    assert "de_book_1.pdf" in context
    assert "Page 42" in context
    assert "de_book_2.pdf" in context
    assert "ETL stands for" in context
    print("✅ Context formatting works correctly")


def test_format_context_empty():
    """Test context formatting with no documents."""
    context = format_context([])
    assert context == ""
    print("✅ Empty context handled correctly")


def test_rag_chain_no_index():
    """Test RAG chain responds correctly when no index is loaded."""
    try:
        from src.rag_chain import RAGChain
        rag = RAGChain()
        result = rag.ask("What is ETL?")
        assert "No PDFs" in result["answer"] or "indexed" in result["answer"].lower()
        assert result["sources"] == []
        print("✅ RAG chain handles no-index state correctly")
    except ValueError as e:
        if "GOOGLE_API_KEY" in str(e):
            print("⚠️ Skipping RAG chain test — API key not set")
        else:
            raise


if __name__ == "__main__":
    print("\n🧪 Running RAG Chain Tests\n" + "=" * 40)
    test_system_prompt_contains_guardrails()
    test_format_context()
    test_format_context_empty()
    test_rag_chain_no_index()
    print("\n" + "=" * 40)
    print("✅ All RAG Chain tests passed!\n")
