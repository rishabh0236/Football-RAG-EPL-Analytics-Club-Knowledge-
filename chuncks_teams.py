import json
from langchain_text_splitters import RecursiveCharacterTextSplitter

with open("team_documents.json") as f:
    docs = json.load(f)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

chunks = []

for doc in docs:

    text_chunks = splitter.split_text(doc["text"])

    for c in text_chunks:

        chunks.append({
            "team": doc["team"],
            "text": c
        })

print("Total chunks:", len(chunks))

with open("team_chunks.json","w") as f:
    json.dump(chunks,f)