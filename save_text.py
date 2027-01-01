from pathlib import Path

import pymupdf


def read_with_pymupdf(path):
    parts = []
    with pymupdf.open(path) as doc:
        for page in doc:
            tables = page.find_tables().tables
            added = set()
            for block in page.get_text("blocks", sort=True):
                box, text, is_image = pymupdf.Rect(block[:4]), block[4], block[6] == 1
                if is_image:
                    continue
                # Is this text part of a table?
                inside = [i for i, t in enumerate(tables) if box.intersects(pymupdf.Rect(t.bbox))]
                if not inside:
                    parts.append(text.strip())
                elif inside[0] not in added:
                    parts.append(tables[inside[0]].to_markdown().strip())
                    added.add(inside[0])
    return "\n\n".join(parts)


def read_with_ocr(path):
    from docling.document_converter import DocumentConverter

    return DocumentConverter().convert(path).document.export_to_markdown()


output = Path("output")
output.mkdir(exist_ok=True)

for path in sorted(Path("data").glob("*.pdf")):
    text, tool = read_with_pymupdf(path), "PyMuPDF"
    if not text:
        text, tool = read_with_ocr(path), "Docling OCR"
    (output / f"{path.stem}.md").write_text(text, encoding="utf-8")
    print(f"{path.name}: {len(text)} characters, read with {tool}")