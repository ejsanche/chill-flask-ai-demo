from flask import Blueprint, render_template, jsonify, request
from app.services import add_entry, get_all_entries, get_entry_count
from app.config import config, get_logger

logger = get_logger(__name__)

diary_bp = Blueprint("diary", __name__, url_prefix="/diary")

@diary_bp.route("/")
def index():
    logger.info("Diary page accessed")
    return render_template("diary/index.html",
        app_name=config["static"]["app_name"],
        placeholder=config["diary"]["placeholder"],
        debug=config["app"]["debug"]
    )

@diary_bp.route("/save", methods=["POST"])
def save_entry():
    data    = request.get_json()
    mood    = data.get("mood", "").strip()
    content = data.get("content", "").strip()

    if not mood or not content:
        logger.warning("Diary save attempted with missing fields")
        return jsonify({"error": "mood and content are required"}), 400

    entry = add_entry(mood, content)
    logger.info(f"Diary entry saved — id: {entry['id']}")
    return jsonify({"success": True, "entry": entry}), 201

@diary_bp.route("/entries")
def entries():
    logger.info("Diary entries requested")
    return jsonify({
        "entries": get_all_entries(),
        "count":   get_entry_count()
    })
