import os
import faiss
import pickle
from openai import OpenAI
from langchain.text_splitter import RecursiveCharacterTextSplitter
import helper
from dotenv import load_dotenv
import numpy as np
import pdb
import time

import sys

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_KEY"))

arg = sys.argv[1].replace("/", "").replace(".", "").capitalize()
path = os.path.exists(os.path.join("./txts/", arg))

if path:
    text_list = helper.read_texts(path)
else:
    exit(1)

text = "\n".join(text_list)
tokens = helper.estimate_tokens(text_list)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100,
    length_function=len,
    is_separator_regex=False,
)

print(f"Splitting {tokens} tokens of text into chunks...text size: ", len(text))
st = time.time()
chunks = splitter.split_text(text)
end = time.time()
print(f"Splitting done in {end - st:.2f} seconds.\n Total chunks: {len(chunks)}")

cont = input("Continue? (y/n): ")
if cont.lower() != "y":
    print("Exiting.")
    exit(0)


def embed(texts, batch_size=100, chunks_file="chunks.pkl", emb_file="embeddings.npy"):
    embeddings = []
    failed_batches = []

    if os.path.exists(emb_file):
        embeddings = list(np.load(emb_file, allow_pickle=True))
        start_idx = 2559
        print(f"Resuming from batch {start_idx // batch_size}")
    else:
        start_idx = 0

    for i in range(start_idx, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        try:
            resp = client.embeddings.create(
                model="text-embedding-3-small",  # https://platform.openai.com/docs/models/text-embedding-3-small
                input=batch,
            )
            embeddings.extend([d.embedding for d in resp.data])

        except Exception as e:
            print(f"Error on batch {i // batch_size + 1}: {e}")
            with open("logger.txt", "a") as log_file:
                log_file.write(
                    f">> CHBAT - Error on batch {i // batch_size + 1}: {e}\n"
                )
            failed_batches.append(i)
            time.sleep(2)
            continue

        np.save(emb_file, np.array(embeddings, dtype="float32"))
        with open(chunks_file, "wb") as f:
            pickle.dump(chunks, f)

        print(f"Saved batch {i // batch_size + 1} / {len(chunks) // batch_size + 1}")

    if failed_batches:
        print(
            f"Completed with {len(failed_batches)} failed batches. Check logger.txt for details."
        )
    else:
        print("All batches completed successfully.")
    return embeddings


print(f"Generating embeddings for {len(chunks)} chunks")
try:
    embeddings = embed(chunks)
except Exception as e:
    print("Error generating embeddings: ", e)
    exit(1)

l = len(embeddings[0])
print(f"{l} embeddings generated.")
index = faiss.IndexFlatL2(l)
index.add(np.array(embeddings).astype("float32"))

faiss.write_index(index, "chunks.index")
