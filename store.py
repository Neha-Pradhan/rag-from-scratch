import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

chunks = json.loads(Path("chunks.json").read_text(encoding="utf-8"))
texts = [c["text"] for c in chunks]

model = SentenceTransformer("all-MiniLM-L6-v2")
vectors = model.encode(texts, normalize_embeddings=True)

# The database is just a folder on your laptop
db = chromadb.PersistentClient(path="vector_db")
collection = db.get_or_create_collection("tires", configuration={"hnsw": {"space": "cosine"}})

# upsert = add it, or update it if it is already there
collection.upsert(
    ids=[f"{c['metadata']['source']}-{c['metadata']['section']}" for c in chunks],
    documents=texts,
    embeddings=vectors.tolist(),
    metadatas=[c["metadata"] for c in chunks],
)

print(f"{collection.count()} chunks stored in vector_db")