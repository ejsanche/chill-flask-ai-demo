from flask import Blueprint, render_template, jsonify
from app.services import get_random_affirmation, get_all_affirmations
from app.config import config, get_logger

logger = get_logger(__name__)

affirmations_bp = Blueprint("affirmations", __name__, url_prefix="/affirmations")

@affirmations_bp.route("/")
def index():
    logger.info("Affirmations page accessed")
    return render_template("affirmations/index.html",
        app_name=config["static"]["app_name"],
        debug=config["app"]["debug"]
    )

@affirmations_bp.route("/random")
def random_affirmation():
    logger.info("Random affirmation requested")
    return jsonify({"text": get_random_affirmation()})

@affirmations_bp.route("/all")
def all_affirmations():
    logger.info("All affirmations requested")
    return jsonify({"affirmations": get_all_affirmations()})
