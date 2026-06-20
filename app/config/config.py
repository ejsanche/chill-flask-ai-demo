import os
import json
from dotenv import load_dotenv

# load .env first
load_dotenv()

def load_settings(path=None):
    if path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base_dir, "settings.json")

    if not os.path.exists(path):
        raise FileNotFoundError(f"Settings file not found: {path}")

    with open(path, "r") as f:
        return json.load(f)

# load settings.json once
settings = load_settings()

# single config object — combines .env + settings.json
config = {
    "app": {
        "secret_key": os.getenv("SECRET_KEY", "fallback-dev-key"),
        "debug":      os.getenv("DEBUG", "false").lower() == "true",
        "host":       os.getenv("HOST", "0.0.0.0"),
        "port":       int(os.getenv("PORT", 5000)),
    },
    "logging": {
        "level":  os.getenv("LOG_LEVEL", "WARNING"),
        "dir":    os.getenv("LOG_DIR", "logs"),
        "format": os.getenv("LOG_FORMAT", "text").lower(),  # text | json
    },
    "static":       settings["static"],
    "affirmations": settings["affirmations"],
    "ui":           settings["ui"],
    "diary":        settings["diary"],
}
