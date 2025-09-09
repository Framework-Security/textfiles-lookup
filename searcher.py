import pickle
import numpy as np
import faiss
from openai import OpenAI
from dotenv import load_dotenv
import os
import sys
import helper
import random
import pdb
import re

EMBD_FILE = "embeddings.npy"
CHUNK_IND = "chunks.index"
CHUNK_PKL = "chunks.pkl"


load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_KEY"))


def load_data():
    if not os.path.exists(EMBD_FILE) or not os.path.exists(CHUNK_PKL):
        raise FileNotFoundError("Missing embeddings.npy or chunks.pkl")

    embeddings = np.load(EMBD_FILE, allow_pickle=True)
    with open(CHUNK_PKL, "rb") as f:
        chunks = pickle.load(f)

    if len(embeddings) != len(chunks):
        raise ValueError("Mismatch: embeddings and chunks are not aligned")

    return np.array(embeddings, dtype="float32"), chunks


def embed_query(query: str) -> np.ndarray:
    resp = client.embeddings.create(model="text-embedding-3-small", input=[query])
    query_emb = resp.data[0].embedding
    return np.array(query_emb, dtype="float32").reshape(1, -1)


def search(query: str, k: int = 5):
    embeddings, chunks = load_data()
    query_emb = embed_query(query)

    emb_norm = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
    q_norm = query_emb / np.linalg.norm(query_emb)
    sims = np.dot(emb_norm, q_norm.T).flatten()

    top_idx = sims.argsort()[-k:][::-1]
    results = [(chunks[i], float(sims[i])) for i in top_idx]
    return results


def find_file(filename):
    for dirpath, _, filenames in os.walk("./txts/"):
        if filename in filenames:
            return os.path.join(dirpath, filename)
    return None


def track_origin(query):
    file = helper.keyword_search(query)

    if len(file) < 1:
        return None

    files = {}
    for str, num in file:
        path = find_file(str)
        files[path] = num

    return files


def read_file(file):
    try:
        with open(file, "r") as f:
            return f.read()
    except UnicodeDecodeError:
        with open(file, "r", encoding="ISO-8859-1") as f:
            return f.read()
    except Exception as e:
        with open(file, "r", encoding="utf-8", errors="replace") as f:
            return f.read()


def mid_section(text, window_size=60):
    mid = len(text) // 2
    half_window = window_size // 2
    start = max(0, mid - half_window)
    end = min(len(text), mid + half_window)
    return text[start:end]


def clean_text(text):
    text = text.replace("\n", " ")
    sequences = re.findall(r"\b(?:\w+\s?)+\b", text)
    sequences = [" ".join(seq.split()) for seq in sequences]
    return max(sequences, key=len)


if __name__ == "__main__":

    if len(sys.argv) <= 0:
        print("Enter a searcher argument encased in quotations.")
        exit(1)
    elif len(sys.argv) > 2:
        print("Enter a searcher argument string encased in quotations.")
        exit(1)
    else:
        arg = sys.argv[1].replace("-", "")

    results = search(arg, k=10)
    if not results:
        print(
            "Embedded vector search returned None, please try again with a modified query."
        )
        exit(1)

    total_str = ""
    ref_files = {}

    for idx, (chunk, score) in enumerate(results, 1):
        section = mid_section(chunk)
        file_dict = track_origin(section)

        if not file_dict:
            section = clean_text(chunk)
            file_dict = track_origin(section)

        if file_dict:
            for item, num in file_dict.items():
                ref_files[item] = num

    for item, num in ref_files.items():
        print(f"{item}")

        if os.path.exists(item):
            total_str += read_file(item)

    tokens = helper.estimate_tokens(total_str)

    with open("query_results.txt", "w") as file:
        file.write(total_str)
        file.close()

