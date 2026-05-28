# Software Requirements Specification (SRS)
## Data Engineering Q&A Bot

**Version:** 1.0  
**Date:** March 2026  

---

## 1. Introduction

### 1.1 Purpose
The purpose of this document is to define the functional and non-functional requirements for the "Data Engineering Q&A Bot." This document is intended as a definitive reference for developers, testers, and documentation writers to understand the system's architecture, scope, and technical implementation.

### 1.2 Scope
The Data Engineering Q&A Bot is an interactive, web-based AI assistant designed strictly for educational purposes. It utilizes a Retrieval-Augmented Generation (RAG) architecture to answer user questions using *only* the contents of 5 user-provided Data Engineering PDF textbooks. It prevents AI "hallucinations" by enforcing source-based grounding and providing exact page citations for every response.

### 1.3 Definitions and Acronyms
* **RAG:** Retrieval-Augmented Generation.
* **LLM:** Large Language Model.
* **FAISS:** Facebook AI Similarity Search (vector database).
* **Vector Store:** A database optimized for storing mathematical embeddings of text for similarity searches.
* **Chunking:** The process of breaking large documents into smaller, overlap-inclusive paragraphs.

---

## 2. Overall Description

### 2.1 Product Perspective
The system is a standalone, locally hosted Python application built on the `Streamlit` framework. It does not require a complex cloud backend database but leverages external API endpoints (Groq Cloud) for executing LLM inference while maintaining local privacy for vector storage and embedding processing.

### 2.2 User Characteristics
The target users are students and data engineering learners who require rapid, accurate, and syllabus-restricted answers. Users range from non-technical individuals using the front-end chat interface, to semi-technical operators capable of providing API keys.

### 2.3 Operating Environment
* **OS:** Cross-platform (Windows, macOS, Linux).
* **Runtime:** Python 3.13+ virtual environment.
* **Interface:** Modern web browser (Chrome, Edge, Safari) communicating with the local Streamlit server.

### 2.4 Design and Implementation Constraints
1. **Source Grounding:** The bot is strictly prohibited from using generalized internet knowledge. 
2. **API Rate Limiting:** Due to constraints with free-tier API providers, the system must aggressively handle HTML 429 Status Codes (Too Many Requests) by catching errors and alerting the user instantly rather than hanging indefinitely.
3. **Local Privacy:** Document indexing and embedding must occur strictly on the user's CPU without transmitting the source PDFs to external servers.

---

## 3. System Features (Functional Requirements)

### 3.1 PDF Ingestion and Processing Pipeline
* **Description:** The system must read and extract text from 5 designated PDF textbooks located in the `data/pdfs` directory.
* **Requirement 1:** The system shall use `PyMuPDF` as the primary extraction engine, falling back to `PyPDF2` if corrupted pages are encountered.
* **Requirement 2:** Extracted text must be paired with metadata including the document title and exact page number.

### 3.2 Text Chunking
* **Description:** The extracted text must be segmented to accommodate LLM context window limits.
* **Requirement 1:** The system shall split documents using `RecursiveCharacterTextSplitter`.
* **Requirement 2:** Chunks must be approximately 1500 characters in length with a 300-character overlap to preserve semantic context across page breaks.

### 3.3 Semantic Embedding and Storage
* **Description:** Text chunks must be converted into numerical vectors to allow natural language similarity searches.
* **Requirement 1:** The system shall use the open-source HuggingFace model `all-MiniLM-L6-v2` (`sentence-transformers`) to vectorize text locally, ensuring 100% privacy and averting external rate limits.
* **Requirement 2:** Vectors shall be stored persistently in a local `FAISS` database.

### 3.4 Conversational Interface and Retrieval
* **Description:** The system must receive user questions, fetch context, and display generated answers.
* **Requirement 1:** The system shall calculate the vector similarity between the user's query and the FAISS index to retrieve the Top-3 most relevant text chunks.
* **Requirement 2:** The system shall format the chunks and query into a strict system prompt instructing the Groq LLM to synthesize an answer.
* **Requirement 3:** Every generated response must include explicit citations derived from the retrieval metadata (e.g., `[From UNIT-1.pdf, Page 12]`).

### 3.5 Speech-to-Text (Voice Input)
* **Description:** Users must be able to ask questions verbally.
* **Requirement 1:** The system shall incorporate a custom front-end component using the browser's native Web Speech API.
* **Requirement 2:** Transcribed audio must be automatically populated into the chat interface for execution.

---

## 4. Non-Functional Requirements

### 4.1 Performance Requirements
* **Inference Speed:** The generation phase shall complete within 3-5 seconds utilizing the Groq Llama-3 API.
* **Local Processing:** The FAISS indexing process must complete within 60 seconds on a standard multi-core consumer CPU without requiring dedicated GPU hardware.

### 4.2 Security Requirements
* Sensitive API credentials (`GROQ_API_KEY`) must never be hard-coded into the source application. They must be isolated in a `.env` file that is excluded from version control systems.

### 4.3 Reliability Requirements
* The system must implement "Fail-Fast" logic during API exhaustion. If the user exceeds Groq Cloud API quotas, the system must immediately intercept the exception and display a user-friendly error dialog, abandoning internal library retry loops that cause UI freezing.

---

## 5. System Architecture
The application employs an orchestrator pattern (`src/rag_chain.py`) connecting the following disparate modules:
1. **Frontend Module (`app.py`, `voice_input.py`):** Captures events, stores session state (chat history variables), and renders Markdown responses.
2. **Retrieval Module (`embeddings.py`, `vector_store.py`):** Manages the `all-MiniLM-L6-v2` pipeline and FAISS I/O operations disk interactions.
3. **Generation Module:** Connects dynamically to the `langchain-groq` interface, injecting Prompts (`prompts.py`) to enforce LLM guardrails regarding hallucinations.

## 6. Technology Stack
* **Language:** Python
* **Web UI:** Streamlit (`v1.x`)
* **Orchestration:** LangChain Core & Community
* **Embeddings Model:** `sentence-transformers` (HuggingFace)
* **LLM Engine:** Groq API (`llama-3.1-8b-instant`)
* **Vector DB Engine:** `faiss-cpu`
* **Parsing Utilities:** `PyMuPDF`, `PyPDF2`
