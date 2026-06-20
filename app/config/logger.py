import json
import logging
import logging.config
import logging.handlers
import time
import os
from queue import Queue

from app.config.config import config

# module-level queue and listener so we can stop it on shutdown
_log_queue    = None
_log_listener = None


# ── JSON Formatter ────────────────────────────────────────────────────────────
class JsonFormatter(logging.Formatter):
    def __init__(self):
        super().__init__()
        self.converter = time.localtime  # system timezone

    def format(self, record):
        log_entry = {
            "timestamp": self.formatTime(record, "%Y-%m-%d %H:%M:%S %Z"),
            "level":     record.levelname,
            "module":    record.module,
            "function":  record.funcName,
            "line":      record.lineno,
            "message":   record.getMessage(),
        }
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)


# ── Text Formatter ────────────────────────────────────────────────────────────
def _make_text_formatter(fmt, datefmt):
    """Create a text formatter using system timezone."""
    formatter = logging.Formatter(fmt, datefmt=datefmt)
    formatter.converter = time.localtime
    return formatter


# ── Setup ─────────────────────────────────────────────────────────────────────
def setup_logging():
    global _log_queue, _log_listener

    base_dir        = os.path.dirname(os.path.abspath(__file__))
    log_config_path = os.path.join(base_dir, "logging.json")

    with open(log_config_path) as f:
        log_cfg = json.load(f)

    log_dir    = config["logging"]["dir"]
    log_level  = config["logging"]["level"]
    log_format = config["logging"]["format"]  # text | json

    # ensure logs folder exists
    os.makedirs(log_dir, exist_ok=True)

    # extension matches format: debug.log or debug.jsonl
    ext = "jsonl" if log_format == "json" else "log"
    for handler in log_cfg["handlers"].values():
        if "filename" in handler:
            basename = os.path.splitext(os.path.basename(handler["filename"]))[0]
            handler["filename"] = os.path.join(log_dir, f"{basename}.{ext}")

    # apply log level
    log_cfg["root"]["level"] = log_level

    # apply dictConfig — sets up all handlers and structure from logging.json
    logging.config.dictConfig(log_cfg)

    # patch formatters post-dictConfig
    root_logger    = logging.getLogger()
    text_fmt       = log_cfg["formatters"]["text"]
    text_formatter = _make_text_formatter(text_fmt["format"], text_fmt["datefmt"])
    json_formatter = JsonFormatter()

    for handler in root_logger.handlers:
        is_file = isinstance(handler, logging.handlers.RotatingFileHandler)
        if is_file and log_format == "json":
            handler.setFormatter(json_formatter)
        else:
            handler.setFormatter(text_formatter)

    # ── Thread: move all file I/O off the main thread ─────────────────────────
    # Separate console (stays on main thread) from file handlers
    # File handlers are handed to QueueListener which runs on its own thread
    console_handlers = []
    file_handlers    = []

    for handler in root_logger.handlers:
        if isinstance(handler, logging.StreamHandler) and \
           not isinstance(handler, logging.handlers.RotatingFileHandler):
            console_handlers.append(handler)
        else:
            file_handlers.append(handler)

    # create the queue
    _log_queue = Queue()

    # QueueListener runs file I/O on a background thread
    _log_listener = logging.handlers.QueueListener(
        _log_queue,
        *file_handlers,
        respect_handler_level=True   # honour each handler's level filter
    )
    _log_listener.start()

    # replace root handlers with:
    # - console handler (direct, synchronous — fast, no delay)
    # - QueueHandler (puts records on queue for background thread)
    queue_handler = logging.handlers.QueueHandler(_log_queue)

    root_logger.handlers = console_handlers + [queue_handler]

    logging.getLogger(__name__).debug(
        f"Logging started — format: {log_format} | level: {log_level} | dir: {log_dir}"
    )


# ── Shutdown ──────────────────────────────────────────────────────────────────
def shutdown_logging():
    """Flush and stop the background logging thread cleanly."""
    global _log_listener
    if _log_listener:
        _log_listener.stop()
        _log_listener = None


# ── Get logger ────────────────────────────────────────────────────────────────
def get_logger(name):
    return logging.getLogger(name)
