# 📘 Data Engineering Q&A Bot

A RAG-powered (Retrieval-Augmented Generation) chatbot that answers Data Engineering questions **exclusively from uploaded PDF textbooks**, with support for **voice input**.

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.57-red?logo=streamlit)
![LangChain](https://img.shields.io/badge/LangChain-1.3-green)
![Groq](https://img.shields.io/badge/Groq-Llama--3-orange?logo=meta)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **PDF Ingestion** | Upload & index up to 5 DE textbook PDFs |
| 🔍 **RAG Q&A** | Answers grounded in PDF content only |
| 📖 **Source Citations** | Every answer includes PDF name + page number |
| 🛡️ **Scope Guard** | Refuses questions not covered in the PDFs |
| 💬 **Chat Interface** | Streamlit chat with full message history |
| 🎤 **Voice Input** | Speak your questions via browser mic |
| 💾 **Export Chat** | Download conversation as text file |

---
LIVE LINK: https://rag-pdf-chatbot-mej3qtrtncanq28km4c4sf.streamlit.app/

## 🧱 Tech Stack

| Component | Technology |
|-----------|------------|
| **LLM** | Groq API (`llama-3.1-8b-instant`) |
| **Language** | Python 3.13 |
| **Web Framework** | Streamlit |
| **PDF Processing** | PyMuPDF + PyPDF2 (dual engine) |
| **Text Chunking** | LangChain RecursiveCharacterTextSplitter |
| **Embeddings** | HuggingFace `all-MiniLM-L6-v2` (local, free) |
| **Vector Store** | FAISS (CPU) |
| **Voice Input** | Browser Web Speech API |

---

## 🚀 Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/data-engineering-qa-bot.git
cd data-engineering-qa-bot
```

### 2. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up API Key
1. Get a free API key from [Groq Console](https://console.groq.com/keys)
2. Create a `.env` file:
```bash
copy .env.example .env
```
3. Paste your key in the `.env` file:
```
GROQ_API_KEY=your_key_here
```

### 5. Add Your PDFs
Place your Data Engineering textbook PDFs in the `data/pdfs/` folder:
```
data/pdfs/
  ├── textbook_1.pdf
  ├── textbook_2.pdf
  ├── textbook_3.pdf
  ├── textbook_4.pdf
  └── textbook_5.pdf
```

### 6. Run the App
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## 📖 How to Use

1. **Place PDFs** in `data/pdfs/` folder
2. **Click "🔄 Index PDFs"** in the sidebar to process your textbooks
3. **Ask questions** by typing in the chat input or clicking the 🎤 mic button
4. **View source citations** below each answer
5. **Export your chat** using the 💾 button in the sidebar

---

## 🎤 Voice Input

Voice input uses the **browser's built-in Web Speech API** — no extra Python packages needed!

- ✅ Works on **Chrome** and **Edge**
- ✅ **Free** — no API costs
- ✅ **No microphone drivers** required
- Click the 🎤 button → speak → click Send

---

## 🛡️ Guardrails

The bot strictly follows these rules:
- ❌ No answers from outside the uploaded PDFs
- ❌ No career advice, tool recommendations, or opinions
- ❌ No code generation
- ✅ Answers only from PDF content
- ✅ Source citation on every answer
- ✅ Graceful refusal for out-of-scope questions

---

## 🔄 Complete Step-by-Step Workflow

The bot works in **two phases** — a one-time ingestion phase and a per-question query phase.

### Phase 1: Ingestion Pipeline (One-Time Setup)

> *Runs once when you click "🔄 Index PDFs". Results are saved to disk for reuse.*

#### Step 1 → PDF Text Extraction (`src/pdf_processor.py`)

The system scans the `data/pdfs/` folder and opens each PDF file. It uses a **dual-engine** approach:
- **Primary engine:** PyMuPDF (`fitz`) — fast and reliable
- **Fallback engine:** PyPDF2 — used if PyMuPDF fails on a file

For every page, it extracts the raw text and tags it with metadata:
```
PageContent(text="ETL stands for...", page_number=12, source_pdf="UNIT-1.pdf")
```

> 🧠 **Analogy:** Imagine opening a textbook, photocopying every page, and writing on each copy: *"This came from UNIT-1.pdf, page 12."*

#### Step 2 → Text Chunking (`src/chunker.py`)

Full pages are too large for effective search. This step splits each page into smaller pieces called **chunks** using LangChain's `RecursiveCharacterTextSplitter`:

| Setting | Value | Purpose |
|---|---|---|
| `chunk_size` | 1500 chars | Each chunk is ~1-2 paragraphs |
| `chunk_overlap` | 300 chars | Adjacent chunks share 300 characters so no sentence is cut in half |

The splitter tries to break at the most natural points: paragraph breaks → newlines → sentence endings → spaces.

Each chunk keeps its original metadata (source PDF + page number).

> 🧠 **Analogy:** You cut each page into 2-3 sticky notes, each containing a focused paragraph. On the back of each note, you write which PDF and page it came from.

#### Step 3 → Embedding — Text to Numbers (`src/embeddings.py`)

Each text chunk is converted into a **384-dimensional vector** (a list of 384 numbers) using the `all-MiniLM-L6-v2` model from HuggingFace.

This model understands language — texts with **similar meanings get similar numbers**, even if they use different words. For example:
- *"ETL is a data integration process"* → `[0.23, -0.45, 0.87, ...]`
- *"Extract Transform Load pipeline"* → `[0.21, -0.43, 0.85, ...]` ← very similar!
- *"The weather is sunny today"* → `[0.91, 0.12, -0.67, ...]` ← completely different

**Important:** This model runs **100% locally on your CPU**. Your PDF text never leaves your machine — no API calls, no costs, full privacy.

> 🧠 **Analogy:** Each sticky note gets a GPS coordinate. Notes about similar topics end up near each other on a map.

#### Step 4 → FAISS Vector Storage (`src/vector_store.py`)

All the vectors are stored in a **FAISS index** (Facebook AI Similarity Search) — a database optimized for finding similar vectors at lightning speed.

- Chunks are processed in **batches of 10** with retry logic and exponential backoff
- The index is **saved to disk** (`vectorstore/` folder) so you don't need to redo this step
- Next time you open the app, click "📂 Load Index" to reload instantly

> 🧠 **Analogy:** You've built a filing cabinet. The GPS coordinates are on the outside of each drawer, so you can find the right notes instantly without reading every one.

---

### Phase 2: Query Pipeline (Every Question)

> *Runs every time you type or speak a question.*

#### Step 5 → User Asks a Question (`app.py` / `components/voice_input.py`)

The user submits a question via:
- **Text:** Type in the chat input box at the bottom
- **Voice:** Click the 🎤 mic button in the sidebar → speak → click "Send to Chat"

Voice input uses the browser's built-in Web Speech API (works on Chrome/Edge, no extra packages needed).

#### Step 6 → Embed the Question (same model as Step 3)

The user's question is converted into a 384-dimensional vector using the **exact same model** (`all-MiniLM-L6-v2`) that was used for the PDF chunks.

Using the same model is critical — it ensures the question's vector and the chunk vectors are in the same "coordinate system" and can be compared meaningfully.

> 🧠 **Analogy:** The librarian converts your question into GPS coordinates on the same map as all the sticky notes.

#### Step 7 → FAISS Similarity Search (`src/vector_store.py`)

FAISS compares the question vector against **every stored chunk vector** and returns the **top 3 closest matches** — the chunks whose meaning is most similar to the question.

```python
retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 3})
```

> 🧠 **Analogy:** The librarian finds the 3 sticky notes whose GPS coordinates are closest to the question's coordinates.

#### Step 8 → Format Context with Sources (`src/prompts.py`)

The 3 retrieved chunks are formatted into a clean, labeled text block:

```
[Source 1: UNIT-1.pdf, Page 12]
ETL stands for Extract, Transform, and Load...

---

[Source 2: UNIT-1.pdf, Page 13]
The ETL pipeline typically involves three stages...

---

[Source 3: UNIT-3.pdf, Page 7]
Modern ETL tools include Apache NiFi, Talend...
```

#### Step 9 → Build Prompt with Guardrails (`src/prompts.py`)

A strict prompt is assembled with two parts:

**System Prompt (the rules):** Tells the AI to ONLY use the provided context, ALWAYS cite sources, NEVER use prior knowledge, and REFUSE out-of-scope questions.

**User Prompt:** Includes the formatted context from Step 8 + the user's question.

#### Step 10 → Generate Answer via Groq LLM (`src/rag_chain.py`)

The complete prompt is sent to Groq's `llama-3.1-8b-instant` model:

| Setting | Value | Why |
|---|---|---|
| `temperature` | 0.1 | Low = factual answers, not creative |
| `max_tokens` | 1024 | Enough for thorough answers |
| `max_retries` | 0 | Fail fast on errors, don't freeze the UI |

If the free tier rate limit is hit (HTTP 429), the user sees an instant error message instead of the app hanging.

#### Step 11 → Extract Source Citations (`src/rag_chain.py`)

Unique source citations are extracted from the retrieved documents and deduplicated:
```python
[{"pdf": "UNIT-1.pdf", "page": 12}, {"pdf": "UNIT-1.pdf", "page": 13}, {"pdf": "UNIT-3.pdf", "page": 7}]
```

#### Step 12 → Display Answer in Chat UI (`app.py`)

The answer is rendered as a formatted bot message with colored source citation badges below it:

> `📄 UNIT-1.pdf • p.12` `📄 UNIT-1.pdf • p.13` `📄 UNIT-3.pdf • p.7`

The conversation is saved to session state for chat history and can be exported as a text file.

---

### Workflow Summary Diagram

```
PHASE 1: ONE-TIME INGESTION
═══════════════════════════
📄 PDFs in data/pdfs/
  ↓
Step 1: Extract text page by page         (pdf_processor.py)
  ↓
Step 2: Split into 1500-char chunks       (chunker.py)
  ↓
Step 3: Convert chunks → 384-dim vectors  (embeddings.py)
  ↓
Step 4: Store in FAISS, save to disk      (vector_store.py)


PHASE 2: EVERY QUESTION
════════════════════════
👤 User types or speaks a question        (app.py)
  ↓
Step 6:  Question → vector (same model)   (embeddings.py)
  ↓
Step 7:  FAISS finds top-3 chunks         (vector_store.py)
  ↓
Step 8:  Format chunks with source labels  (prompts.py)
  ↓
Step 9:  Build prompt: rules + context + Q (prompts.py)
  ↓
Step 10: Send to Groq Llama-3 → answer    (rag_chain.py)
  ↓
Step 11: Extract source citations         (rag_chain.py)
  ↓
Step 12: Display answer + badges in UI    (app.py)
```

---

## 📁 Project Structure

```
data-engineering-qa-bot/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── .env                      # API key (GROQ_API_KEY=xxx)
├── .env.example              # Template
├── README.md                 # This file
│
├── src/
│   ├── __init__.py
│   ├── pdf_processor.py      # PDF loading & text extraction
│   ├── chunker.py            # Text splitting / chunking
│   ├── embeddings.py         # Local embedding model (HuggingFace)
│   ├── vector_store.py       # FAISS index creation & retrieval
│   ├── rag_chain.py          # RAG pipeline orchestration
│   └── prompts.py            # System prompts & templates
│
├── components/
│   ├── __init__.py
│   └── voice_input.py        # Voice input (Web Speech API)
│
├── data/
│   └── pdfs/                 # Your PDF textbooks go here
│
├── vectorstore/              # Persisted FAISS index (auto-generated)
│
├── docs/
│   ├── SRS_Data_Engineering_QA_Bot.md
│   └── project_documentation.md
│
└── tests/
    ├── test_pdf_processor.py
    ├── test_rag_chain.py
    └── sample_queries.py
```

---

## 🧪 Running Tests

```bash
python tests/test_pdf_processor.py
python tests/test_rag_chain.py
python tests/sample_queries.py    # Requires indexed PDFs
```

---

## 📝 License

This project is for educational purposes.
