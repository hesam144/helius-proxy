from flask import jsonify


def handle_proxy_error(error):
    """Return a standardized JSON error response for proxy failures."""
    return jsonify({"error": str(error)}), 500


def register_error_handlers(app):
    """Register shared error handlers on the Flask app."""

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "Internal server error"}), 500

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Not found"}), 404
