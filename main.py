import os
import logging

import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024  # 1 MB

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

HELIUS_API_KEY = os.getenv("HELIUS_API_KEY")
if not HELIUS_API_KEY:
    raise ValueError("HELIUS_API_KEY environment variable is not set.")

PROXY_API_KEY = os.getenv("PROXY_API_KEY")
if not PROXY_API_KEY:
    raise ValueError("PROXY_API_KEY environment variable is not set.")

ALLOWED_RPC_METHODS = {
    "getAccountInfo",
    "getBalance",
    "getBlock",
    "getBlockHeight",
    "getBlockProduction",
    "getBlockCommitment",
    "getBlocks",
    "getBlocksWithLimit",
    "getBlockTime",
    "getClusterNodes",
    "getEpochInfo",
    "getEpochSchedule",
    "getFeeForMessage",
    "getFirstAvailableBlock",
    "getGenesisHash",
    "getHealth",
    "getHighestSnapshotSlot",
    "getIdentity",
    "getInflationGovernor",
    "getInflationRate",
    "getInflationReward",
    "getLargestAccounts",
    "getLatestBlockhash",
    "getLeaderSchedule",
    "getMaxRetransmitSlot",
    "getMaxShredInsertSlot",
    "getMinimumBalanceForRentExemption",
    "getMultipleAccounts",
    "getProgramAccounts",
    "getRecentPerformanceSamples",
    "getRecentPrioritizationFees",
    "getSignaturesForAddress",
    "getSignatureStatuses",
    "getSlot",
    "getSlotLeader",
    "getSlotLeaders",
    "getStakeActivation",
    "getStakeMinimumDelegation",
    "getSupply",
    "getTokenAccountBalance",
    "getTokenAccountsByDelegate",
    "getTokenAccountsByOwner",
    "getTokenLargestAccounts",
    "getTokenSupply",
    "getTransaction",
    "getTransactionCount",
    "getVersion",
    "getVoteAccounts",
    "isBlockhashValid",
    "minimumLedgerSlot",
    "requestAirdrop",
    "sendTransaction",
    "simulateTransaction",
}

HELIUS_RPC_URL = f"https://mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}"


def _authenticate():
    """Validate the caller's API key from the Authorization header or x-api-key."""
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
    else:
        token = request.headers.get("x-api-key", "")

    if not token or token != PROXY_API_KEY:
        return False
    return True


@app.route("/")
def home():
    return jsonify({"status": "ok"}), 200


@app.route("/rpc", methods=["POST"])
def proxy_rpc():
    if not _authenticate():
        return jsonify({"error": "Unauthorized"}), 401

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    method = body.get("method")
    if not isinstance(method, str) or method not in ALLOWED_RPC_METHODS:
        return jsonify({"error": f"RPC method not allowed: {method}"}), 403

    try:
        headers = {"Content-Type": "application/json"}
        response = requests.post(HELIUS_RPC_URL, json=body, headers=headers, timeout=30)
        return (
            response.content,
            response.status_code,
            {"Content-Type": response.headers.get("Content-Type", "application/json")},
        )
    except requests.exceptions.Timeout:
        logger.exception("Upstream request timed out")
        return jsonify({"error": "Upstream request timed out."}), 504
    except requests.exceptions.RequestException:
        logger.exception("Upstream request failed")
        return jsonify({"error": "Upstream request failed."}), 502
    except Exception:
        logger.exception("Unexpected error in proxy_rpc")
        return jsonify({"error": "Internal server error."}), 500


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8080)
