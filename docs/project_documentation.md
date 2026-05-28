# Data Engineering Q&A Bot: Technical Documentation

## 1. Project Overview & Objective
The Data Engineering Q&A Bot is an AI-powered conversational interface designed to answer questions strictly grounded in a specific set of 5 Data Engineering textbooks/PDFs.

The primary objective of this project is to build a reliable educational tool that entirely avoids AI "hallucinations." Instead of pulling generalized knowledge from the internet, the bot uses a Retrieval-Augmented Generation (RAG) architecture to find exact paragraphs from the provided syllabus and synthesize answers, providing page-level citations for every response. 

## 2. Tech Stack and Key Libraries
The project utilizes a modern Python-based AI stack:
* **UI & Frontend:** `streamlit` (Rapid deployment of interactive web applications)
* **LLM Orchestration:** `langchain`, `langchain-groq`, `langchain-huggingface`
* **Text Generation (LLM):** **Groq API** (`llama-3.1-8b-instant`). Chosen for its ultra-fast inference speeds and generous free tier, replacing standard Google Generative AI limiting endpoints.
* **Embeddings:** `sentence-transformers` via HuggingFace (`all-MiniLM-L6-v2`). Runs locally on the CPU, providing high-quality vectorization without API constraints or rate limits.
* **Vector Database:** `faiss-cpu` (Facebook AI Similarity Search). Enables blazing-fast nearest-neighbor searches in locally saved indexes.
* **PDF Extraction:** `PyMuPDF` (primary, fast parsing) and `PyPDF2` (fallback mechanism).

## 3. High-Level Architecture Design
The architecture follows a standard **Retrieval-Augmented Generation (RAG)** pipeline.

### Phase 1: Data Ingestion Pipeline (One-Time Execution)
This phase transforms static PDFs into a searchable mathematical memory.
1. **Document Loading:** The 5 PDFs located in `data/pdfs/` are ingested using PyMuPDF. Text is extracted alongside metadata (Source PDF name, Page Number).
2. **Text Splitting (Chunking):** Raw text is passed through LangChain’s `RecursiveCharacterTextSplitter`. Text is broken into chunks of 1500 characters with a 300-character overlap, ensuring no sentence or thought is split aggressively.
3. **Embedding:** The chunks are passed to the HuggingFace `all-MiniLM-L6-v2` model, which converts the human-readable text into fixed-size mathematical vectors (dense 384-dimensional embeddings).
4. **Vector Storage:** The vectors are stored in a FAISS index and saved to the local `vectorstore/` directory on disk. This prevents the need to re-read PDFs on every application boot.

### Phase 2: Retrieval & Generation Pipeline (Runtime Execution)
This phase handles active user conversations.
1. **Input Interface:** The user submits a query via the Streamlit chat box or the browser-native Voice-to-Text widget.
2. **Vectorization of Query:** The user's specific query is embedded into a mathematical vector using the same HuggingFace model.
3. **Vector Search:** FAISS calculates the mathematical distance between the query vector and the pre-indexed textbook vectors, fetching the Top-3 most relevant chunks.
4. **Prompt Assembly:** The system constructs a strict prompt telling the AI: *"You are a data engineering assistant. Answer the user using ONLY these text snippets. Always cite the Source and Page number."*
5. **Inference:** The context and the query are sent to Groq's Llama-3 model. It generates a natural language response.
6. **Output Delivery:** The response is streamed back to the Streamlit UI, persisting in the session state chat history.

## 4. Software Component Breakdown
Here is the functional structure of the source code:

* **`app.py`:** The main entry point. Sets up the UI, handles state management (`st.session_state`), and controls the chat loops.
* **`components/voice_input.py`:** A custom HTML/JS component leveraging the Web Speech API to allow users to dictate questions via microphone directly inside Streamlit.
* **`src/rag_chain.py`:** The central orchestrator. Implements `_init_llm` for Groq, loads the FAISS index, builds the QA prompt template, and runs the `invoke` retrieval execution with explicit rate limit error-catching.
* **`src/vector_store.py`:** Handles the creation and disk-saving of the FAISS index, using batching techniques to manage memory safely.
* **`src/embeddings.py`:** Configures and returns the `HuggingFaceEmbeddings` pipeline.
* **`src/chunker.py`:** Handles document subdivision using LangChain splitters.
* **`src/pdf_processor.py`:** Iterates through binary PDF files and extracts raw string dictionaries.

## 5. Security and Rate Limiting Measures
* API Keys (like `GROQ_API_KEY`) are stored in an ignored `.env` file, ensuring credentials are never exposed in version control.
* Local Embeddings guarantee that none of the private PDF data is sent to over-the-internet embedding APIs.
* The system actively monitors Groq API limits (capturing 429 status codes) to ensure graceful failure messages over application crashes.
