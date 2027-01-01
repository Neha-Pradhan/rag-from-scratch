import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
collection = chromadb.PersistentClient(path="vector_db").get_collection("tires")

question = input("Ask me about our tires: ")
vector = model.encode([question], normalize_embeddings=True).tolist()

result = collection.query(query_embeddings=vector, n_results=3)

for metadata, distance in zip(result["metadatas"][0], result["distances"][0]):
    # Chroma gives distance, so 1 - distance = similarity
    print(f"{1 - distance:.2f}  {metadata['tire']}, {metadata['section']}  ({metadata['source']})")