"""
src/loader.py — Stage 1: read PDFs and return their text, page by page.

Output format: a list of "page records", one dictionary per page:
    {"text": "...page text...", "source": "Handbook.pdf", "page": 12}
The "source" and "page" are METADATA: they let us cite our sources later.
"""
from pathlib import Path

from pypdf import PdfReader

import config


def load_pdf(pdf_path: Path) -> list[dict]:
    """Read ONE pdf and return one record per page that contains text."""
    reader = PdfReader(pdf_path)
    pages = []

    # enumerate(..., start=1) gives us human page numbers (1, 2, 3...)
    # instead of Python's 0, 1, 2...
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""   # "or ''" protects against None

        # PDFs break lines in the middle of sentences. split() + join()
        # collapses all runs of spaces/newlines into single spaces, so a
        # sentence stays one continuous piece of text.
        text = " ".join(text.split())

        # Skip blank pages and image-only pages: nothing to search in them.
        if not text:
            continue

        pages.append({
            "text": text,
            "source": pdf_path.name,   # file name, e.g. "Handbook.pdf"
            "page": page_number,
        })
    return pages


def load_all_pdfs(folder: Path = config.DOCS_DIR) -> list[dict]:
    """Read EVERY pdf in the folder and return all page records together."""
    all_pages = []
    pdf_files = sorted(folder.glob("*.pdf"))   # sorted = same order every run

    if not pdf_files:
        print(f"⚠️  No PDF files found in {folder}")
        return all_pages

    for pdf_path in pdf_files:
        pages = load_pdf(pdf_path)
        print(f"Loaded {pdf_path.name}: {len(pages)} pages with text")
        all_pages.extend(pages)
    return all_pages


# This block runs ONLY when you run this file directly (a quick self-test).
# When another file imports loader.py, this block is skipped.
if __name__ == "__main__":
    pages = load_all_pdfs()

    if pages:
        total_chars = sum(len(p["text"]) for p in pages)
        print(f"\nTotal: {len(pages)} pages, {total_chars:,} characters")

        first = pages[0]
        print("\n--- Preview of the first page ---")
        print(f"source: {first['source']} | page: {first['page']}")
        print(first["text"][:300] + " ...")