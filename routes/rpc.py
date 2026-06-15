from flask import Blueprint

from config import HELIUS_API_KEY, HELIUS_BASE_URL
from utils.proxy import forward_request
from utils.errors import handle_proxy_error

rpc_bp = Blueprint("rpc", __name__)


@rpc_bp.route("/rpc", methods=["POST"])
def proxy_rpc():
    url = f"{HELIUS_BASE_URL}/{HELIUS_API_KEY}/rpc"
    try:
        return forward_request(url)
    except Exception as e:
        return handle_proxy_error(e)
