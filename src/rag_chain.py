"""
RAG Chain — Orchestrates the full Retrieval-Augmented Generation pipeline.
PDF → Chunks → Embeddings → FAISS → Gemini Flash → Cited Answer.
"""

import os
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from dotenv import load_dotenv

from src.pdf_processor import load_all_pdfs
from src.chunker import create_chunks
from src.vector_store import create_vector_store, load_vector_store
from src.prompts import SYSTEM_PROMPT, QA_PROMPT_TEMPLATE, format_context

load_dotenv()


class RAGChain:
    """Full RAG pipeline: ingest PDFs → retrieve → generate answers."""

    def __init__(self, pdf_directory: str = "data/pdfs", vectorstore_dir: str = "vectorstore"):
        self.pdf_directory = pdf_directory
        self.vectorstore_dir = vectorstore_dir
        self.vector_store = None
        self.llm = None
        self.chat_history = []  # Simple list-based memory
        self._init_llm()

    def _init_llm(self):
        """Initialize the Groq LLM. Reloads .env each time."""
        # Always reload .env to pick up key changes
        load_dotenv(override=True)
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("❌ GROQ_API_KEY not set. Check your .env file.")

        self._current_api_key = api_key
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            api_key=api_key,
            temperature=0.1,
            max_tokens=1024,
            max_retries=0
        )

    def _ensure_fresh_llm(self):
        """Re-init LLM if the API key in .env has changed."""
        load_dotenv(override=True)
        current_key = os.getenv("GROQ_API_KEY")
        if current_key and current_key != getattr(self, '_current_api_key', None):
            print("🔄 API key changed — reinitializing LLM and vector store...")
            self._init_llm()
            if self.vector_store:
                self.load_existing_index()

    def ingest_pdfs(self) -> bool:
        """Process all PDFs: extract → chunk → embed → store in FAISS."""
        print("\n" + "=" * 60)
        print("🚀 Starting PDF Ingestion Pipeline")
        print("=" * 60)

        # Step 1: Extract text from PDFs
        pages = load_all_pdfs(self.pdf_directory)
        if not pages:
            print("❌ No pages extracted. Check your PDF directory.")
            return False

        # Step 2: Chunk the text
        documents = create_chunks(pages)
        if not documents:
            print("❌ No chunks created.")
            return False

        # Step 3: Create vector store
        self.vector_store = create_vector_store(documents, self.vectorstore_dir)

        print("\n" + "=" * 60)
        print("✅ PDF Ingestion Complete!")
        print(f"   📄 PDFs processed: {len(set(p.source_pdf for p in pages))}")
        print(f"   📃 Pages extracted: {len(pages)}")
        print(f"   📦 Chunks created: {len(documents)}")
        print("=" * 60 + "\n")

        return True

    def load_existing_index(self) -> bool:
        """Try to load a previously built FAISS index."""
        self.vector_store = load_vector_store(self.vectorstore_dir)
        return self.vector_store is not None

    def ask(self, question: str) -> dict:
        """
        Ask a question and get a RAG-grounded answer.
        Includes retry logic for rate-limited free-tier API.

        Returns:
            dict with keys: 'answer', 'sources'
        """
        # Check if API key changed in .env
        self._ensure_fresh_llm()

        if not self.vector_store:
            return {
                "answer": "⚠️ No PDFs have been indexed yet. Please upload and process your PDFs first.",
                "sources": []
            }

        # Retrieve relevant documents
        retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 3}
        )

        try:
            relevant_docs = retriever.invoke(question)
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg or 'Quota' in error_msg:
                return {
                    "answer": "🛑 **API Quota Reached (Retrieval Phase):** Google's Free Tier limits have been exceeded, or your current key has no free tier quota (`limit: 0`). Please wait or use a different key with valid billing/quota.",
                    "sources": []
                }
            return {
                "answer": f"❌ Error retrieving context: {error_msg[:200]}",
                "sources": []
            }

        if not relevant_docs:
            return {
                "answer": "I couldn't find any relevant information in the uploaded textbooks for your question.",
                "sources": []
            }

        # Format context with source citations
        context = format_context(relevant_docs)

        # Build the prompt
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(SYSTEM_PROMPT),
            HumanMessagePromptTemplate.from_template(QA_PROMPT_TEMPLATE)
        ])

        # Generate answer with fast-fail logic for rate limits
        chain = prompt | self.llm
        
        try:
            response = chain.invoke({
                "context": context,
                "question": question
            })
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "rate limit" in error_msg.lower():
                return {
                    "answer": (
                        "🛑 **API Quota Reached:** Groq's Free Tier limits have been exceeded.\n\n"
                        "Please wait a few minutes before trying again."
                    ),
                    "sources": []
                }
            else:
                return {
                    "answer": f"❌ **Error generating answer:** {error_msg[:300]}\n\nPlease try again.",
                    "sources": []
                }

        # Extract unique sources
        sources = []
        seen = set()
        for doc in relevant_docs:
            source = doc.metadata.get("source", "Unknown")
            page = doc.metadata.get("page", "N/A")
            key = f"{source}_p{page}"
            if key not in seen:
                sources.append({"pdf": source, "page": page})
                seen.add(key)

        # Save to memory
        self.chat_history.append({"question": question, "answer": response.content})
        if len(self.chat_history) > 5:
            self.chat_history = self.chat_history[-5:]

        return {
            "answer": response.content,
            "sources": sources
        }

    def get_indexed_pdfs(self) -> list[str]:
        """Get list of PDFs that have been indexed."""
        if not os.path.exists(self.pdf_directory):
            return []
        return [f for f in os.listdir(self.pdf_directory) if f.lower().endswith('.pdf')]

    def clear_memory(self):
        """Clear conversation memory."""
        self.chat_history = []
