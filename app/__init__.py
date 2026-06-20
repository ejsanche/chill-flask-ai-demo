from flask import Flask, redirect, url_for
from app.config import config, get_logger
from app.config.logger import setup_logging, shutdown_logging
import atexit

# setup logging first — starts background thread
setup_logging()

logger = get_logger(__name__)

def create_app():
    app = Flask(__name__)

    app.secret_key = config["app"]["secret_key"]
    app.debug      = config["app"]["debug"]

    # register blueprints
    from app.routes import affirmations_bp, diary_bp
    app.register_blueprint(affirmations_bp)
    app.register_blueprint(diary_bp)

    # root redirect
    @app.route("/")
    def index():
        return redirect(url_for("affirmations.index"))

    # flush and stop logging thread cleanly on exit
    atexit.register(shutdown_logging)

    logger.info(f"Starting {config['static']['app_name']} v{config['static']['version']}")
    return app
