from __future__ import annotations

import os

from flask import Flask, jsonify


app = Flask(__name__)
web_app_url = os.getenv("WEB_APP_URL", "http://localhost:3000")


@app.get("/")
def index() -> tuple[dict[str, str], int]:
    return jsonify({"service": "telegram-p2p-marketplace", "status": "running"}), 200


@app.get("/health")
def health() -> tuple[dict[str, str], int]:
    return jsonify({"status": "ok", "web_app_url": web_app_url}), 200