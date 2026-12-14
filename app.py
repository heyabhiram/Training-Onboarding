import os
import socket
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    hostname = socket.gethostname()
    training_day = os.environ.get("TRAINING_DAY", "unset")
    return f"Hostname: {hostname} | TRAINING_DAY: {training_day}"


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

