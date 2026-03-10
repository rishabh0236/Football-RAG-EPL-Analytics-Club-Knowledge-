import json
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

# -----------------------------
# CONFIG
# -----------------------------

VECTOR_DB_PATH = "vector_db"
COLLECTION_NAME = "football_knowledge"

# -----------------------------
# LOAD MODEL
# -----------------------------

print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

# -----------------------------
# CONNECT QDRANT
# -----------------------------

client = QdrantClient(path=VECTOR_DB_PATH)

# -----------------------------
# CREATE COLLECTION
# -----------------------------

client.recreate_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(
        size=384,
        distance=Distance.COSINE
    )
)

print("Vector collection created")

# -----------------------------
# LOAD CHUNKS
# -----------------------------

with open("team_chunks.json", "r", encoding="utf-8") as f:
    chunks = json.load(f)

print("Total chunks:", len(chunks))

# -----------------------------
# CREATE EMBEDDINGS
# -----------------------------

points = []

for idx, chunk in tqdm(enumerate(chunks), total=len(chunks)):

    text = chunk["text"]
    team = chunk["team"]

    embedding = model.encode(text)

    points.append(
        PointStruct(
            id=idx,
            vector=embedding.tolist(),
            payload={
                "team": team,
                "text": text
            }
        )
    )

# -----------------------------
# INSERT INTO VECTOR DB
# -----------------------------

client.upsert(
    collection_name=COLLECTION_NAME,
    points=points
)

print("Vector DB built successfully!")
print("Total vectors stored:", len(points))

# close client cleanly
client.close()

print("Vector DB built successfully!")
print("Total vectors stored:", len(points))