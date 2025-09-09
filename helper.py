import os
import re
import time
import threading
import sys

from flask import Flask, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import tiktoken

import pdb

from dotenv import load_dotenv

load_dotenv()


def get_client_ip(request):
    if "X-Forwarded-For" in request.headers:
        return request.headers["X-Forwarded-For"].split(",")[0].strip()
    elif "X-Real-IP" in request.headers:
        return request.headers["X-Real-IP"]
    return request.remote_addr


def keyword_search(keyword):
    directory = "./txts"
    matches = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(".txt"):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        for i, line in enumerate(f, 1):
                            if keyword in line:
                                matches.append((file, i))
                except UnicodeDecodeError:
                    with open(filepath, "r", encoding="ISO-8859-1") as f:
                        for i, line in enumerate(f, 1):
                            if keyword in line:
                                matches.append((file, i))
                except Exception as e:
                    print(f"Could not read {filepath}: {e}")
    return matches


def read_texts(root_dir):
    file_texts = []
    for dirpath, _, filenames in os.walk(root_dir):
        for fname in filenames:
            if fname.endswith(".txt"):
                file_path = os.path.join(dirpath, fname)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        file_texts.append(f.read())
                except UnicodeDecodeError:
                    with open(file_path, "r", encoding="ISO-8859-1") as f:
                        file_texts.append(f.read())
                except Exception as e:
                    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                        file_texts.append(f.read())
                    print(f"#! Warning: read {file_path} with replacement due to {e}")
    return file_texts


def estimate_tokens(text_list):
    encoding = tiktoken.encoding_for_model("gpt-4o")
    total = 0
    for text in text_list:
        tokens = len(encoding.encode(text))
        total += tokens
    return total
