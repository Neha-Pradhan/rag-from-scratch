from docling.document_converter import DocumentConverter

converter = DocumentConverter()
result = converter.convert("data/winterpeak-scanned.pdf")

print(result.document.export_to_markdown())