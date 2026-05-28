"""
📘 Data Engineering Q&A Bot — Main Streamlit Application
RAG-powered chatbot grounded on PDF textbooks with voice input.
"""

import streamlit as st
import os
import sys
import time

# Add project root to path and set working directory
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)
os.chdir(PROJECT_ROOT)

from src.rag_chain import RAGChain
from components.voice_input import voice_input_component
from dotenv import load_dotenv

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

# ──────────────────────────────────────────────
# Page Config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Data Engineering Q&A Bot",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ──────────────────────────────────────────────
# Custom CSS — Premium Dark Theme
# ──────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Global ── */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* ── Header ── */
    .main-header {
        text-align: center;
        padding: 2rem 1rem 1.5rem;
        margin-bottom: 1rem;
    }

    .main-header h1 {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.3rem;
        letter-spacing: -0.5px;
    }

    .main-header p {
        font-size: 1rem;
        color: #8898aa;
        font-weight: 400;
    }

    /* ── Chat Messages ── */
    .chat-message {
        padding: 1.2rem 1.5rem;
        border-radius: 16px;
        margin-bottom: 1rem;
        line-height: 1.7;
        font-size: 0.95rem;
        animation: messageIn 0.3s ease-out;
    }

    @keyframes messageIn {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .user-message {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.12) 0%, rgba(118, 75, 162, 0.12) 100%);
        border: 1px solid rgba(102, 126, 234, 0.2);
        border-left: 4px solid #667eea;
    }

    .bot-message {
        background: rgba(45, 206, 137, 0.06);
        border: 1px solid rgba(45, 206, 137, 0.15);
        border-left: 4px solid #2dce89;
    }

    /* ── Source Citation ── */
    .source-badge {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 12px;
        background: rgba(102, 126, 234, 0.1);
        border: 1px solid rgba(102, 126, 234, 0.2);
        border-radius: 20px;
        font-size: 0.78rem;
        color: #667eea;
        font-weight: 600;
        margin: 2px 4px 2px 0;
    }

    /* ── Sidebar ── */
    .sidebar-card {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.08) 100%);
        border: 1px solid rgba(102, 126, 234, 0.15);
        border-radius: 14px;
        padding: 1.2rem;
        margin-bottom: 1rem;
    }

    .sidebar-card h3 {
        font-size: 0.9rem;
        font-weight: 700;
        margin-bottom: 0.6rem;
        color: #667eea;
    }

    .pdf-item {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 6px 0;
        font-size: 0.82rem;
        color: #525f7f;
        border-bottom: 1px solid rgba(0,0,0,0.04);
    }

    .pdf-item:last-child { border-bottom: none; }

    /* ── Stats ── */
    .stats-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
        margin-top: 10px;
    }

    .stat-card {
        background: rgba(255,255,255,0.5);
        border-radius: 10px;
        padding: 12px;
        text-align: center;
        border: 1px solid rgba(0,0,0,0.06);
    }

    .stat-value {
        font-size: 1.4rem;
        font-weight: 800;
        background: linear-gradient(135deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .stat-label {
        font-size: 0.7rem;
        color: #8898aa;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* ── Typing Indicator ── */
    .typing-indicator {
        display: flex;
        gap: 4px;
        padding: 8px 0;
    }
    .typing-indicator span {
        width: 8px;
        height: 8px;
        background: #667eea;
        border-radius: 50%;
        animation: bounce 1.4s infinite ease-in-out;
    }
    .typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
    .typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

    @keyframes bounce {
        0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
        40% { transform: scale(1); opacity: 1; }
    }

    /* ── Streamlit overrides ── */
    .stChatMessage {
        background: transparent !important;
        border: none !important;
    }

    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8f9fe 0%, #f1f3f9 100%);
    }

    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        font-family: 'Inter', sans-serif;
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Initialize Session State
# ──────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdfs_indexed" not in st.session_state:
    st.session_state.pdfs_indexed = False

if "voice_text" not in st.session_state:
    st.session_state.voice_text = None

if "total_questions" not in st.session_state:
    st.session_state.total_questions = 0

if "rag_chain" not in st.session_state:
    st.session_state.rag_chain = None

if "api_key_set" not in st.session_state:
    st.session_state.api_key_set = bool(os.getenv("GROQ_API_KEY"))


def get_rag_chain():
    """Get or create the RAG chain (lazy initialization)."""
    if st.session_state.rag_chain is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return None
        st.session_state.rag_chain = RAGChain(
            pdf_directory="data/pdfs",
            vectorstore_dir="vectorstore"
        )
    return st.session_state.rag_chain


# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <span style="font-size: 3rem;">📘</span>
        <h2 style="font-size: 1.3rem; font-weight: 800; margin: 0.5rem 0 0.2rem;
            background: linear-gradient(135deg, #667eea, #764ba2);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            DE Q&A Bot
        </h2>
        <p style="font-size: 0.8rem; color: #8898aa; margin: 0;">
            PDF-Grounded • Voice Enabled
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── API Key ──
    st.markdown('<div class="sidebar-card"><h3>🔑 API Key</h3>', unsafe_allow_html=True)
    env_key = os.getenv("GROQ_API_KEY", "")
    if env_key:
        st.success("✅ API key loaded from .env")
    else:
        api_key_input = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="Paste your Groq API key",
            help="Get a free key from https://console.groq.com/keys"
        )
        if api_key_input:
            os.environ["GROQ_API_KEY"] = api_key_input
            st.session_state.api_key_set = True
            st.session_state.rag_chain = None  # Reset to re-init with new key
            st.success("✅ API key set!")
            st.rerun()
        else:
            st.warning("⚠️ Enter your API key to start")
    st.markdown('</div>', unsafe_allow_html=True)

    st.divider()

    # ── PDF Management ──
    st.markdown('<div class="sidebar-card"><h3>📂 PDF Textbooks</h3>', unsafe_allow_html=True)

    pdf_dir = "data/pdfs"
    os.makedirs(pdf_dir, exist_ok=True)

    pdf_files = [f for f in os.listdir(pdf_dir) if f.lower().endswith('.pdf')] if os.path.exists(pdf_dir) else []

    if pdf_files:
        for pdf in sorted(pdf_files):
            st.markdown(f'<div class="pdf-item">📄 {pdf}</div>', unsafe_allow_html=True)
        st.markdown(f"<p style='font-size: 0.75rem; color: #8898aa; margin-top: 8px;'>{len(pdf_files)} PDF(s) found</p>", unsafe_allow_html=True)
    else:
        st.info("📁 Place your PDFs in `data/pdfs/` folder")

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Index / Re-index Button ──
    if pdf_files:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Index PDFs", use_container_width=True, type="primary"):
                rag = get_rag_chain()
                if rag:
                    with st.spinner("Processing PDFs..."):
                        success = rag.ingest_pdfs()
                        if success:
                            st.session_state.pdfs_indexed = True
                            st.success("✅ PDFs indexed!")
                            st.rerun()
                        else:
                            st.error("❌ Indexing failed")
                else:
                    st.error("❌ Set API key first")

        with col2:
            if st.button("📂 Load Index", use_container_width=True):
                rag = get_rag_chain()
                if rag:
                    loaded = rag.load_existing_index()
                    if loaded:
                        st.session_state.pdfs_indexed = True
                        st.success("✅ Index loaded!")
                        st.rerun()
                    else:
                        st.warning("No saved index found")
                else:
                    st.error("❌ Set API key first")

    # ── Stats ──
    st.markdown(f"""
    <div class="sidebar-card">
        <h3>📊 Session Stats</h3>
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{len(pdf_files)}</div>
                <div class="stat-label">PDFs</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{st.session_state.total_questions}</div>
                <div class="stat-label">Questions</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Voice Input ──
    st.divider()
    st.markdown("### 🎤 Voice Input")
    voice_result = voice_input_component()
    if voice_result and isinstance(voice_result, str):
        st.session_state.voice_text = voice_result

    # ── Actions ──
    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.total_questions = 0
        rag = get_rag_chain()
        if rag:
            rag.clear_memory()
        st.rerun()

    # ── Export Chat ──
    if st.session_state.messages:
        chat_text = "\n\n".join([
            f"{'👤 User' if m['role'] == 'user' else '🤖 Bot'}: {m['content']}"
            for m in st.session_state.messages
        ])
        st.download_button(
            "💾 Export Chat",
            data=chat_text,
            file_name="de_qa_chat_export.txt",
            mime="text/plain",
            use_container_width=True
        )


# ──────────────────────────────────────────────
# Main Content Area
# ──────────────────────────────────────────────

# Header
st.markdown("""
<div class="main-header">
    <h1>📘 Data Engineering Q&A Bot</h1>
    <p>Ask any Data Engineering question — answers are grounded in your PDF textbooks</p>
</div>
""", unsafe_allow_html=True)

# Status banner
if not st.session_state.api_key_set:
    st.error("🔑 **Enter your Groq API Key** in the sidebar to get started. Get a free key from [Groq Console](https://console.groq.com/keys).")
elif not st.session_state.pdfs_indexed:
    # Try auto-loading existing index on first run
    rag = get_rag_chain()
    if rag and rag.load_existing_index():
        st.session_state.pdfs_indexed = True
    else:
        st.warning("⚠️ **No PDFs indexed yet.** Place your PDFs in `data/pdfs/` and click **🔄 Index PDFs** in the sidebar.")

# ──────────────────────────────────────────────
# Chat Interface
# ──────────────────────────────────────────────

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="👤" if message["role"] == "user" else "📘"):
        st.markdown(message["content"])

        # Show source citations for bot messages
        if message["role"] == "assistant" and "sources" in message:
            if message["sources"]:
                source_html = " ".join([
                    f'<span class="source-badge">📄 {s["pdf"]} • p.{s["page"]}</span>'
                    for s in message["sources"]
                ])
                st.markdown(f"<div style='margin-top: 8px;'>{source_html}</div>", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Handle Voice Input
# ──────────────────────────────────────────────
if st.session_state.voice_text:
    voice_query = st.session_state.voice_text
    st.session_state.voice_text = None

    # Add user message
    st.session_state.messages.append({"role": "user", "content": f"🎤 {voice_query}"})
    with st.chat_message("user", avatar="👤"):
        st.markdown(f"🎤 {voice_query}")

    # Get bot response
    with st.chat_message("assistant", avatar="📘"):
        with st.spinner("Thinking..."):
            rag = get_rag_chain()
            result = rag.ask(voice_query) if rag else {"answer": "❌ API key not set.", "sources": []}

        st.markdown(result["answer"])

        if result["sources"]:
            source_html = " ".join([
                f'<span class="source-badge">📄 {s["pdf"]} • p.{s["page"]}</span>'
                for s in result["sources"]
            ])
            st.markdown(f"<div style='margin-top: 8px;'>{source_html}</div>", unsafe_allow_html=True)

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"]
    })
    st.session_state.total_questions += 1
    st.rerun()

# ──────────────────────────────────────────────
# Chat Input (Text)
# ──────────────────────────────────────────────
if prompt := st.chat_input("Ask a Data Engineering question...", key="chat_input"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    # Get bot response
    with st.chat_message("assistant", avatar="📘"):
        with st.spinner(""):
            # Typing indicator
            typing_placeholder = st.empty()
            typing_placeholder.markdown("""
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
            """, unsafe_allow_html=True)

            rag = get_rag_chain()
            result = rag.ask(prompt) if rag else {"answer": "❌ API key not set. Please enter it in the sidebar.", "sources": []}
            typing_placeholder.empty()

        st.markdown(result["answer"])

        # Source badges
        if result["sources"]:
            source_html = " ".join([
                f'<span class="source-badge">📄 {s["pdf"]} • p.{s["page"]}</span>'
                for s in result["sources"]
            ])
            st.markdown(f"<div style='margin-top: 8px;'>{source_html}</div>", unsafe_allow_html=True)

    # Save bot response
    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"]
    })
    st.session_state.total_questions += 1
    st.rerun()
