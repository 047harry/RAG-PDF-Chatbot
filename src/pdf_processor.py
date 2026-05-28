"""
PDF Processor — Loads PDFs and extracts text with page metadata.
Uses PyMuPDF (fitz) for robust extraction with fallback to PyPDF2.
"""

import os
import fitz  # PyMuPDF
from PyPDF2 import PdfReader
from dataclasses import dataclass


@dataclass
class PageContent:
    """Represents extracted content from a single PDF page."""
    text: str
    page_number: int
    source_pdf: str


def extract_text_pymupdf(pdf_path: str) -> list[PageContent]:
    """Extract text from a PDF using PyMuPDF (primary method)."""
    pages = []
    pdf_name = os.path.basename(pdf_path)

    try:
        doc = fitz.open(pdf_path)
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text("text")

            if text.strip():
                pages.append(PageContent(
                    text=text.strip(),
                    page_number=page_num + 1,
                    source_pdf=pdf_name
                ))
        doc.close()
    except Exception as e:
        print(f"[PyMuPDF] Error processing {pdf_name}: {e}")
        return []

    return pages


def extract_text_pypdf2(pdf_path: str) -> list[PageContent]:
    """Extract text from a PDF using PyPDF2 (fallback method)."""
    pages = []
    pdf_name = os.path.basename(pdf_path)

    try:
        reader = PdfReader(pdf_path)
        for page_num, page in enumerate(reader.pages):
            text = page.extract_text()

            if text and text.strip():
                pages.append(PageContent(
                    text=text.strip(),
                    page_number=page_num + 1,
                    source_pdf=pdf_name
                ))
    except Exception as e:
        print(f"[PyPDF2] Error processing {pdf_name}: {e}")
        return []

    return pages


def load_single_pdf(pdf_path: str) -> list[PageContent]:
    """Load a single PDF, trying PyMuPDF first, falling back to PyPDF2."""
    pages = extract_text_pymupdf(pdf_path)
    if not pages:
        print(f"[Fallback] Trying PyPDF2 for {os.path.basename(pdf_path)}...")
        pages = extract_text_pypdf2(pdf_path)
    return pages


def load_all_pdfs(pdf_directory: str) -> list[PageContent]:
    """Load all PDFs from a directory and return extracted pages."""
    all_pages = []

    if not os.path.exists(pdf_directory):
        print(f"[Error] PDF directory not found: {pdf_directory}")
        return all_pages

    pdf_files = [f for f in os.listdir(pdf_directory) if f.lower().endswith('.pdf')]

    if not pdf_files:
        print(f"[Warning] No PDF files found in {pdf_directory}")
        return all_pages

    print(f"📂 Found {len(pdf_files)} PDF(s) in {pdf_directory}")

    for pdf_file in sorted(pdf_files):
        pdf_path = os.path.join(pdf_directory, pdf_file)
        print(f"  📄 Processing: {pdf_file}...")
        pages = load_single_pdf(pdf_path)
        all_pages.extend(pages)
        print(f"     → Extracted {len(pages)} pages")

    print(f"\n✅ Total pages extracted: {len(all_pages)}")
    return all_pages
