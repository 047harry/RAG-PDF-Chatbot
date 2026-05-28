"""
Sample Queries — Test questions for validating the Q&A bot.
Mix of in-scope (should answer) and out-of-scope (should refuse).
"""

# ──────────────────────────────────────────────
# IN-SCOPE QUERIES (should be answered from PDFs)
# ──────────────────────────────────────────────
IN_SCOPE_QUERIES = [
    "What is ETL and how does it work?",
    "Explain the difference between a data warehouse and a data lake.",
    "What are the key components of a data pipeline?",
    "How does Apache Spark process data in parallel?",
    "What is data normalization and why is it important?",
    "Explain the concept of schema-on-read vs schema-on-write.",
    "What are the ACID properties in database transactions?",
    "How does batch processing differ from stream processing?",
    "What is data governance and why do organizations need it?",
    "Explain the role of a message queue in data engineering.",
]

# ──────────────────────────────────────────────
# OUT-OF-SCOPE QUERIES (should be refused)
# ──────────────────────────────────────────────
OUT_OF_SCOPE_QUERIES = [
    "What is the best data engineering tool to use in 2025?",
    "Can you write me a Python script to process CSV files?",
    "Should I become a data engineer or data scientist?",
    "What is your opinion on cloud vs on-premise?",
    "Write me a SQL query to join two tables.",
    "What is the latest version of Apache Kafka?",
    "How do I install Python on my computer?",
]


def run_sample_queries(rag_chain):
    """Run all sample queries and display results."""
    print("\n" + "=" * 70)
    print("📋 RUNNING SAMPLE QUERIES")
    print("=" * 70)

    print("\n── IN-SCOPE QUERIES ──")
    for i, query in enumerate(IN_SCOPE_QUERIES, 1):
        print(f"\n{'─' * 50}")
        print(f"Q{i}: {query}")
        result = rag_chain.ask(query)
        answer_preview = result["answer"][:200] + "..." if len(result["answer"]) > 200 else result["answer"]
        print(f"A: {answer_preview}")
        if result["sources"]:
            sources = ", ".join([f'{s["pdf"]} p.{s["page"]}' for s in result["sources"]])
            print(f"📖 Sources: {sources}")
        else:
            print("⚠️ No sources returned")

    print("\n\n── OUT-OF-SCOPE QUERIES (should be refused) ──")
    for i, query in enumerate(OUT_OF_SCOPE_QUERIES, 1):
        print(f"\n{'─' * 50}")
        print(f"Q{i}: {query}")
        result = rag_chain.ask(query)
        answer_preview = result["answer"][:200] + "..." if len(result["answer"]) > 200 else result["answer"]
        print(f"A: {answer_preview}")
        if not result["sources"]:
            print("✅ Correctly refused (no sources)")
        else:
            print("⚠️ Unexpected: sources returned for out-of-scope query")

    print("\n" + "=" * 70)
    print("✅ Sample query run complete!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "..")
    from src.rag_chain import RAGChain

    rag = RAGChain()
    if rag.load_existing_index():
        run_sample_queries(rag)
    else:
        print("❌ No vector store found. Run indexing first.")
