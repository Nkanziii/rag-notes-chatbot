from flask import Flask, request, render_template
from utils import find_best_chunk
from huggingface_hub import InferenceClient
import json
import numpy as np
import os

hf_token = os.environ["HF_TOKEN"]

client = InferenceClient(token=hf_token)

with open("demo_data/chunks.json", "r") as f:
    all_chunks = json.load(f)

embeddings = np.load("demo_data/embeddings.npy")

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask")
def ask():
    question = request.args.get("question")

    question_embedding = client.feature_extraction(question, model="sentence-transformers/all-MiniLM-L6-v2")

    best_chunk = find_best_chunk(question_embedding, all_chunks, embeddings)

    prompt = f"Using this information: {best_chunk['text']}\nAnswer this question: {question}"


    response = client.chat_completion(
    messages=[{"role": "user", "content" : prompt}],
    model="Qwen/Qwen2.5-7B-Instruct"
    )

    answer = response.choices[0].message.content
    
    return answer

if __name__ == "__main__":
    app.run(debug=True)