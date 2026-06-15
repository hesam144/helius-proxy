import requests
from flask import request


def forward_request(url, timeout=30):
    """Forward the incoming JSON request to the given URL and return the response.

    This is the shared proxy utility that handles:
    - Extracting JSON from the incoming Flask request
    - Setting appropriate headers
    - Forwarding the request to the upstream service
    - Returning the upstream response content and status code
    """
    headers = {"Content-Type": "application/json"}
    response = requests.post(
        url,
        json=request.get_json(),
        headers=headers,
        timeout=timeout,
    )
    return response.content, response.status_code
