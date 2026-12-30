from flask import Flask, request, render_template
from utils import find_best_chunk
import json
import numpy as np
import os
from fastembed import TextEmbedding
from groq import Groq

model = TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")

hf_token = os.environ["GROQ_API_KEY"]

client = Groq(api_key=os.environ["GROQ_API_KEY"])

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

    question_embedding = list(model.embed([question]))[0]

    best_chunk = find_best_chunk(question_embedding, all_chunks, embeddings)

    prompt = f"Using this information: {best_chunk['text']}\nAnswer this question: {question}"


    response = client.chat.completions.create(
    messages=[{"role": "user", "content" : prompt}],
    model="openai/gpt-oss-20b"
    )

    answer = response.choices[0].message.content
    
    return answer

if __name__ == "__main__":
    app.run(debug=True)