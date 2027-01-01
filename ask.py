import chromadb
import ollama
from sentence_transformers import SentenceTransformer

RULES = """You answer questions about Zentrova tires.
Use only the context given to you. Do not use anything else you know.
If the answer is not in the context, say "I don't know".
Check the tire name carefully, as some names are very similar.
Read every chunk before you answer."""

model = SentenceTransformer("all-MiniLM-L6-v2")
collection = chromadb.PersistentClient(path="vector_db").get_collection("tires")

question = input("Ask me about our tires: ")

# 1. Retrieval: find the closest chunks
vector = model.encode([question], normalize_embeddings=True).tolist()
result = collection.query(query_embeddings=vector, n_results=5)

# 2. Augmented: put the chunks and the question into one prompt
context = "\n\n---\n\n".join(
    f"Source: {metadata['source']}\n{text}"
    for text, metadata in zip(result["documents"][0], result["metadatas"][0])
)
prompt = f"Context:\n{context}\n\nQuestion: {question}"

# 3. Generation: let the LLM answer
response = ollama.chat(
    model="llama3.2",
    messages=[{"role": "system", "content": RULES}, {"role": "user", "content": prompt}],
    options={"temperature": 0},
)
print("\n" + response.message.content)
print("\nChunks used:")
for metadata in result["metadatas"][0]:
    print(f"- {metadata['tire']}, {metadata['section']} ({metadata['source']})")