from flask import Flask

from routes.rpc import rpc_bp
from utils.errors import register_error_handlers

app = Flask(__name__)

register_error_handlers(app)
app.register_blueprint(rpc_bp)


@app.route("/")
def home():
    return "Helius Proxy is running."


if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8080)
