from datetime import datetime
from app.config import config, get_logger

logger = get_logger(__name__)

# in-memory store — cleared on app restart
_entries = []

def add_entry(mood, content):
    max_entries = config["diary"]["max_entries"]

    entry = {
        "id":        len(_entries) + 1,
        "mood":      mood,
        "content":   content,
        "timestamp": datetime.now().strftime("%B %d, %Y at %I:%M %p")
    }

    _entries.append(entry)

    # trim if over max
    if len(_entries) > max_entries:
        _entries.pop(0)

    logger.debug(f"Diary entry added — id: {entry['id']} mood: {mood}")
    return entry

def get_all_entries():
    logger.debug(f"Returning {len(_entries)} diary entries")
    return list(reversed(_entries))  # newest first

def get_entry_count():
    return len(_entries)
