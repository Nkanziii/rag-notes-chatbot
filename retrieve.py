from sentence_transformers import SentenceTransformer
import json
import numpy as np
import os

user_id = "niki"
user_folder = f"data/{user_id}"

os.makedirs(user_folder, exist_ok=True)

model = SentenceTransformer("all-MiniLM-L6-v2")

with open(user_folder + "/chunks.json","r") as f:
    all_chunks = json.load(f)

embeddings = np.load(user_folder + "/embeddings.npy")

question = "what is a tensor"
question_embedding = model.encode(question)

best_score = -1
best_index = None

for i in range(len(embeddings)):
    chunk_vector = embeddings[i]
    similarity = np.dot(question_embedding, chunk_vector) / (np.linalg.norm(question_embedding) * np.linalg.norm(chunk_vector))

    if similarity > best_score:
        best_score = similarity
        best_index = i


print(all_chunks[best_index]["text"])
print(all_chunks[best_index]["source"])