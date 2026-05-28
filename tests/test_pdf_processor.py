"""
Tests for PDF Processor module.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.pdf_processor import load_all_pdfs, load_single_pdf, PageContent


def test_page_content_dataclass():
    """Test PageContent dataclass creation."""
    page = PageContent(
        text="Sample text about ETL",
        page_number=1,
        source_pdf="test_book.pdf"
    )
    assert page.text == "Sample text about ETL"
    assert page.page_number == 1
    assert page.source_pdf == "test_book.pdf"
    print("✅ PageContent dataclass works correctly")


def test_load_nonexistent_directory():
    """Test loading from a directory that doesn't exist."""
    pages = load_all_pdfs("nonexistent_directory")
    assert pages == []
    print("✅ Handles nonexistent directory gracefully")


def test_load_empty_directory():
    """Test loading from an empty directory."""
    test_dir = "tests/temp_empty_dir"
    os.makedirs(test_dir, exist_ok=True)
    pages = load_all_pdfs(test_dir)
    assert pages == []
    os.rmdir(test_dir)
    print("✅ Handles empty directory gracefully")


def test_pdf_loading_integration():
    """Integration test: loads actual PDFs if available."""
    pdf_dir = "data/pdfs"
    if not os.path.exists(pdf_dir) or not os.listdir(pdf_dir):
        print("⚠️ Skipping integration test — no PDFs in data/pdfs/")
        return

    pages = load_all_pdfs(pdf_dir)
    assert len(pages) > 0, "Should extract at least one page"
    assert all(isinstance(p, PageContent) for p in pages)
    assert all(p.text.strip() for p in pages)
    assert all(p.page_number >= 1 for p in pages)
    print(f"✅ Integration test passed — extracted {len(pages)} pages")


if __name__ == "__main__":
    print("\n🧪 Running PDF Processor Tests\n" + "=" * 40)
    test_page_content_dataclass()
    test_load_nonexistent_directory()
    test_load_empty_directory()
    test_pdf_loading_integration()
    print("\n" + "=" * 40)
    print("✅ All PDF Processor tests passed!\n")
