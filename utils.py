import numpy as np

def clean_text(text):

    words = text.split()

    return " ".join(words)


def chunk_text(text, chunk_size):

    chunks = []
    
    words = text.split()
    
    for i in range(0, len(words), chunk_size):
        chunks.append(" ".join(words[i: i + chunk_size]))

    return chunks

def find_best_chunk(question, model, all_chunks, embeddings):
    question_embedding = model.encode(question)

    best_score = -1
    best_index = None

    for i in range(len(embeddings)):
        chunk_vector = embeddings[i]
        similarity = np.dot(question_embedding, chunk_vector) / (np.linalg.norm(question_embedding) * np.linalg.norm(chunk_vector))

        if similarity > best_score:
            best_score = similarity
            best_index = i

    return all_chunks[best_index]