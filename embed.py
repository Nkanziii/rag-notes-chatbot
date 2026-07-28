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

texts = []

for chunk in all_chunks:
    texts.append(chunk["text"])

embeddings = model.encode(texts)

np.save(user_folder + "/embeddings.npy", embeddings)

