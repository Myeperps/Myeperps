import logging, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

from flask import Flask, jsonify
from flask_cors import CORS
from app.config import Config
from app.utils.logger import get_logger

logger = get_logger(__name__)


def create_app(config_class: type = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.json.ensure_ascii = False
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    logging.getLogger("werkzeug").setLevel(logging.WARNING)

    from app.api.market import bp as market_bp
    from app.api.position import bp as position_bp
    from app.api.funding import bp as funding_bp
    from app.api.portfolio import bp as portfolio_bp

    app.register_blueprint(market_bp, url_prefix="/api/market")
    app.register_blueprint(position_bp, url_prefix="/api/position")
    app.register_blueprint(funding_bp, url_prefix="/api/funding")
    app.register_blueprint(portfolio_bp, url_prefix="/api/portfolio")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "myeperps"})

    logger.info("Myeperps backend initialized")
    return app
