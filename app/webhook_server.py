# app/webhook_server.py
from flask import Flask, request, abort, jsonify
import json
import time
import os

app = Flask(__name__)

LOG_FILE = "push_events.log"

@app.route("/webhook/github", methods=["POST"])
def github_webhook():
    event = request.headers.get("X-GitHub-Event")

    # Solo aceptamos eventos push
    if event != "push":
        return jsonify({"status": "ignored"}), 200

    payload = request.json
    if not payload:
        abort(400, "No payload")

    data = {
        "timestamp": int(time.time()),
        "repository": payload.get("repository", {}).get("full_name"),
        "branch": payload.get("ref"),
        "pusher": payload.get("pusher", {}).get("name"),
        "commits": [c.get("id") for c in payload.get("commits", [])]
    }

    # Guardar en un log para evidencia
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False) + "\n")

    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
