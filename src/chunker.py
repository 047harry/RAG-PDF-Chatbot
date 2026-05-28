"""
Text Chunker — Splits extracted PDF text into overlapping chunks
suitable for embedding and retrieval.
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from src.pdf_processor import PageContent


def create_chunks(
    pages: list[PageContent],
    chunk_size: int = 1500,
    chunk_overlap: int = 300
) -> list[Document]:
    """
    Split extracted pages into overlapping chunks with metadata.

    Args:
        pages: List of PageContent objects from PDF extraction.
        chunk_size: Maximum characters per chunk.
        chunk_overlap: Overlap between consecutive chunks for context continuity.

    Returns:
        List of LangChain Document objects with metadata (source, page).
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    documents = []

    for page in pages:
        # Create chunks from this page's text
        chunks = text_splitter.split_text(page.text)

        for chunk in chunks:
            doc = Document(
                page_content=chunk,
                metadata={
                    "source": page.source_pdf,
                    "page": page.page_number
                }
            )
            documents.append(doc)

    print(f"📦 Created {len(documents)} chunks from {len(pages)} pages")
    return documents
