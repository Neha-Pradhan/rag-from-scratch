from pathlib import Path

import pdfplumber
import pymupdf

for path in sorted(Path("data").glob("*.pdf")):
    print(f"\n=== {path.name} ===")

    # PyMuPDF
    with pymupdf.open(path) as doc:
        text = "".join(page.get_text() for page in doc)
        tables = [t.extract() for page in doc for t in page.find_tables().tables]
    print(f"PyMuPDF    | characters: {len(text)} | tables: {len(tables)}")

    # pdfplumber
    with pdfplumber.open(path) as pdf:
        text = "".join(page.extract_text() or "" for page in pdf.pages)
        tables = [t for page in pdf.pages for t in page.extract_tables()]
    print(f"pdfplumber | characters: {len(text)} | tables: {len(tables)}")