from fastembed import TextEmbedding
from utils import find_best_chunk
import json 
import numpy as np
import os
from huggingface_hub import InferenceClient

hf_token = os.environ["HF_TOKEN"]


user_id = "niki"
user_folder = f"data/{user_id}"

os.makedirs(user_folder, exist_ok=True)


model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")

with open(user_folder + "/chunks.json", "r") as f:
    all_chunks = json.load(f)

embeddings = np.load(user_folder + "/embeddings.npy")

question = input("Ask a question")

question_embedding = list(model.embed([question]))[0]

best_chunk = find_best_chunk(question_embedding, all_chunks, embeddings)

prompt = f"Using this information: {best_chunk['text']}\nAnswer this question: {question}"

client = InferenceClient(token=hf_token)

response = client.chat_completion(
    messages=[{"role": "user", "content" : prompt}],
    model="Qwen/Qwen2.5-7B-Instruct"
)

answer = response.choices[0].message.content
print(answer)