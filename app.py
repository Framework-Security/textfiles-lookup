import os
import subprocess
from datetime import datetime
import pdb

from flask import Flask, jsonify, request, g
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.security import generate_password_hash, check_password_hash
import redis
import helper
import json
import re
import requests

app = Flask(__name__)

redis_client = redis.Redis(host="localhost", port=6379, db=0)

linkdirs = {
    "Computers":"http://textfiles.com/computers/",
    "Hack":"http://textfiles.com/hacking/",
    "Programming":"http://textfiles.com/programming/",
    "Piracy": "http://textfiles.com/piracy/",
    "Internet":"http://textfiles.com/internet/",
    "Phreak":"https://textfiles.com/phreak",
    "Viruses":"http://textfiles.com/virus/"
}

def global_client():
    if helper.get_client_ip(request) != "127.0.0.1":
        return "global"
    else:
        return "local"


limiter = Limiter(
    key_func=global_client,
    storage_uri="redis://localhost:6379",
    app=app,
    default_limits=["50 per day", "1 per second", "10 per minute"],
)


@app.before_request
def before_request():
    client_header = request.headers.get("Client", "None")
    client_ip = helper.get_client_ip(request)
    timestamp = datetime.utcnow().isoformat()
    log_line = f"{timestamp} - Client: {client_header}, IP: {client_ip}\n"

    with open("logger.txt", "a") as log_file:
        log_file.write(log_line)


@app.route("/api", methods=["GET"])
def home():
    return (
        "Welcome to the Text File Search API! Developed by Framework Security, the search API uses AI to search through known references and writeups to retrieve cyber information.",
        200,
    )


@app.route("/api/topics", methods=["GET"])
def topics():
    topics_list = [item.capitalize() for item in os.listdir("./txts/")]
    return jsonify(topics_list), 200


@app.route("/api/key_search", methods=["GET"])
def key_search():
    keyword = request.args.get("keyword", "").strip().lower()
    if not keyword:
        return jsonify({"error": "Keyword parameter is required"}), 400

    matches = helper.keyword_search(keyword)
    results = [{file} for file, line in matches]
    results = {"Files found:": len(results)}
    return jsonify(results), 200


@app.route("/api/tokens", methods=["GET"])
def tokens():
    text = helper.read_texts("./txts/")
    tokens = helper.estimate_tokens(text)
    return jsonify({"tokens": tokens}), 200


@app.route("/api/search", methods=["GET"])
def search():
    q = request.args.get("query", "")
    if len(q) > 100:
        return (
            jsonify(
                {
                    "error": "Query too long. Maximum 100 characters allowed. Enter a search topic, not an agent prompt."
                }
            ),
            400,
        )

    result = subprocess.run(
        ["python3", "searcher.py", q], capture_output=True, text=True
    )

    output = result.stdout
    err = result.stderr
    output = output.split('\n')

    urls = []
    valid_links = []
    for path in output:
        for title, link in linkdirs.items():
            if title in path:
                item = path.split("/")
                result = '/'.join(item[3:])
                url = f"{link}{result}"
                urls.append(url)
    
    for link in urls:
        try:
            response = requests.head(link, allow_redirects=True, timeout=5)
            if response.status_code == 200:
                valid_links.append(link)
                continue
        except:
            continue
    
    if err:
        with open("errors.log", "a") as f:
            f.write(f"\nErr In Searcher > {err}\n")

    return jsonify({"Files found": valid_links})


if __name__ == "__main__":
    app.run()

