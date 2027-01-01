# RAG from scratch

A small chatbot that answers questions about tires from four PDFs. It runs free on a laptop.
Zentrova Tires is a made-up company, and all the data is invented.

## RAG in one page

**What:** find the right pieces of your documents, add them to the prompt, let the LLM answer.

**Why not fine-tune?** It teaches style better than facts, needs retraining when facts change, and can't show a source.

**Why not paste everything?** You pay for every token on every question, and the LLM can miss the one line that matters. For a few short documents, pasting is fine.

| Step | What it does | What I used | Why | Watch out for |
|---|---|---|---|---|
| 1. Ingestion | PDF to clean text | PyMuPDF, Docling for scans | Simple tool first, OCR only when needed | Scans return empty text with no error |
| 2. Chunking | Cut into meaningful parts | One section per chunk, plus metadata | Clear headings, tables stay whole | A row separated from its header |
| 3. Embeddings | Text to numbers (384 each) | all-MiniLM-L6-v2 | Small, free, local | Use the same model for chunks and questions |
| 4. Vector database | Store once, search fast | Chroma, cosine similarity | Runs from a folder | The index is approximate: speed for a little accuracy |
| 5. Retrieval | Find the closest chunks | Top 5 | The best chunk isn't always first | Similar names score almost the same |
| 6. Generation | Answer from the chunks | Llama 3.2 on Ollama | Free, no API key | Tell it to say "I don't know" |

## What I found

- **Tables:** on a table without borders, PyMuPDF found it and pdfplumber (default settings) missed it.
- **Scans:** both read 0 characters from the scanned page. Docling read it, with every number in the table correct.
- **Top 1 is not enough:** the right tire came first for 1 of 3 test questions, but was in the top 3 for all of them.
- **Near twins:** CityGrip scored 0.72 and CityGrip Plus 0.70 on the same question, with different max loads. The tire name inside each chunk tells them apart.
- **Small prompt changes matter:** after I edited one line of the prompt, the January question went from "WinterPeak" to "I don't know". The chunk about snow wasn't in the top 3. Sending the top 5, and telling the LLM to read every chunk, fixed it.
- **Final answers:** 3 out of 3 correct after that fix, including "I don't know" for a price that is in no PDF.

## If the answer is wrong, check in this order

1. Is the text in the extracted file? If not, fix **ingestion**.
2. Is it whole inside one chunk? If not, fix **chunking**.
3. Is that chunk among the ones sent to the LLM? If not, fix **retrieval**.
4. All yes? Then fix the **prompt or the LLM**.

## What it can't do yet

- Read the charts inside the PDFs
- Handle documents with different headings (the section names are typed into the code)
- Prove its quality: three questions is a demo, not an evaluation

**Next:** hybrid search (BM25 + embeddings) for exact sizes, reranking, and a proper evaluation set.

## Run it

Install [Ollama](https://ollama.com) first, then:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull llama3.2

python save_text.py   # PDFs to text
python chunk.py       # text to 12 chunks
python store.py       # chunks to the vector database
python ask.py         # ask a question
```

Extras: `ingest.py` compares two PDF libraries, `ocr.py` reads the scanned page, `embed.py` draws the heatmap and map, and `search.py` shows the closest chunks without the LLM.
