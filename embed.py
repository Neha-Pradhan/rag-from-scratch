import json
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns
from sentence_transformers import SentenceTransformer
from sklearn.decomposition import PCA

QUESTIONS = [
    "What should I fit for driving in the mountains in January?",
    "I have a heavy electric car, which tire suits it?",
    "Which tire can handle mud and gravel?",
]
COLORS = {"CityGrip": "#118AB2", "CityGrip Plus": "#EF476F", "TrailMax": "#06B48A", "WinterPeak": "#3D348B"}
BACKGROUND = "#FFF9F0"

chunks = json.loads(Path("chunks.json").read_text(encoding="utf-8"))
labels = [f"{c['metadata']['tire']}, {c['metadata']['section']}" for c in chunks]

# Turn the chunks and the questions into numbers, with the same model
model = SentenceTransformer("all-MiniLM-L6-v2")
chunk_vectors = model.encode([c["text"] for c in chunks], normalize_embeddings=True)
question_vectors = model.encode(QUESTIONS, normalize_embeddings=True)
print(f"Each chunk is now {chunk_vectors.shape[1]} numbers. The first five: {chunk_vectors[0][:5].round(3)}")

# Cosine similarity: higher means closer in meaning
scores = question_vectors @ chunk_vectors.T
for question, row in zip(QUESTIONS, scores):
    print(f"\n{question}")
    for i in row.argsort()[::-1][:3]:
        print(f"  {row[i]:.2f}  {labels[i]}")

sns.set_theme(style="white", rc={"figure.facecolor": BACKGROUND, "axes.facecolor": BACKGROUND})

# Picture 1: heatmap
plt.figure(figsize=(11, 8))
sns.heatmap(scores.T, annot=True, fmt=".2f", cmap="mako_r", linewidths=2, linecolor=BACKGROUND,
            yticklabels=labels, xticklabels=["Mountains in\nJanuary", "Heavy\nelectric car", "Mud and\ngravel"])
plt.title("Which chunk is closest to the question?", fontsize=18, weight="bold", loc="left", pad=16)
plt.xticks(rotation=0)
plt.savefig("heatmap.png", dpi=200, bbox_inches="tight")
plt.close()

# Picture 2: map, with the numbers squeezed down to 2 so we can draw them
pca = PCA(n_components=2).fit(chunk_vectors)
points, star = pca.transform(chunk_vectors), pca.transform(question_vectors[:1])[0]
plt.figure(figsize=(11, 8))
for tire, color in COLORS.items():
    rows = [i for i, c in enumerate(chunks) if c["metadata"]["tire"] == tire]
    plt.scatter(points[rows, 0], points[rows, 1], s=260, color=color, label=tire)
for (x, y), c in zip(points, chunks):
    plt.annotate(c["metadata"]["section"], (x, y), xytext=(0, 13), textcoords="offset points", ha="center", fontsize=9)
plt.scatter(*star, marker="*", s=700, color="#FFD166", edgecolor="#2B2D42", label="Question: mountains in January")
plt.title("12 chunks on a map", fontsize=18, weight="bold", loc="left", pad=16)
plt.xticks([])
plt.yticks([])
plt.legend(frameon=False, loc="upper left", bbox_to_anchor=(1, 1), markerscale=0.6)
sns.despine(left=True, bottom=True)
plt.savefig("map.png", dpi=200, bbox_inches="tight")
print("\nSaved heatmap.png and map.png")