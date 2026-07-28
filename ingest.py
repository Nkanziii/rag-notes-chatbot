from pypdf import PdfReader
from utils import clean_text, chunk_text
import json
import os

user_id = "niki"
user_folder = f"data/{user_id}"

os.makedirs(user_folder, exist_ok=True)

files = os.listdir("notes")
all_chunks = []

for filename in files:
    if filename.endswith(".pdf"):
        filepath = "notes/" + filename
        reader = PdfReader(filepath)


        for page in reader.pages:
            text = page.extract_text()
            cleaned = clean_text(text)
            chunks = chunk_text(cleaned, 100) 
            for chunk in chunks:
                dictionary = {"text": chunk, "source": filename}
                all_chunks.append(dictionary)

with open(user_folder + "/chunks.json", "w") as f:
    json.dump(all_chunks, f)
    


