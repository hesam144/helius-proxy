import os


def get_required_env(name):
    """Retrieve a required environment variable or raise with a clear message."""
    value = os.getenv(name)
    if not value:
        raise ValueError(f"{name} environment variable is not set.")
    return value


HELIUS_API_KEY = get_required_env("HELIUS_API_KEY")
HELIUS_BASE_URL = os.getenv("HELIUS_BASE_URL", "https://mainnet.helius.xyz/v1")
