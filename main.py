import logging
import os

import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

HELIUS_API_KEY = os.getenv("HELIUS_API_KEY")
if not HELIUS_API_KEY:
    raise ValueError("HELIUS_API_KEY environment variable is not set.")

UPSTREAM_TIMEOUT_SECONDS = int(os.getenv("UPSTREAM_TIMEOUT_SECONDS", "30"))


@app.route("/")
def home():
    return "✅ Helius Proxy is running."


@app.route("/rpc", methods=["POST"])
def proxy_rpc():
    helius_url = f"https://mainnet.helius.xyz/v1/{HELIUS_API_KEY}/rpc"

    body = request.get_json(silent=True)
    if body is None:
        logger.warning("Received request with invalid or missing JSON body")
        return jsonify({"error": "Request body must be valid JSON"}), 400

    headers = {"Content-Type": "application/json"}

    try:
        response = requests.post(
            helius_url,
            json=body,
            headers=headers,
            timeout=UPSTREAM_TIMEOUT_SECONDS,
        )
    except requests.exceptions.Timeout:
        logger.error("Upstream request to Helius timed out")
        return jsonify({"error": "Upstream request timed out"}), 504
    except requests.exceptions.ConnectionError as e:
        logger.error("Failed to connect to Helius: %s", e)
        return jsonify({"error": "Failed to connect to upstream"}), 502
    except requests.exceptions.RequestException as e:
        logger.error("Unexpected upstream request error: %s", e)
        return jsonify({"error": "Upstream request failed"}), 502

    return (
        response.content,
        response.status_code,
        {"Content-Type": response.headers.get("Content-Type", "application/json")},
    )


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8080)
