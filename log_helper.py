# Datei: log_helper.py
import logging

import datetime
import os
import threading

# Aktualisierte Farbcodes
class LogColors:
    CRITICAL = '\033[0;31m'  # Rot
    SUCCESS = '\033[0;32m'   # Grün
    ERROR = '\033[0;33m'     # Gelb
    SYSTEM = '\033[0;34m'    # Blau
    INFO = '\033[0;35m'      # Lila
    USER_ACTION = '\033[0;36m' # Cyan
    NORMAL = '\033[0;37m'    # Weiß
    DEBUG = '\033[0;90m'     # Grau


# functions called with (type, level, message) after every log call, e.g. the discord log channel
listeners = []

# Es wird immer nach logs/latest.log geloggt. Beim Start und bei Tageswechsel wird
# latest.log nach logs/DD-MM-YYYY.log archiviert (bzw. -1, -2, ... falls schon vorhanden)
_LOG_DIR = "logs"
_LATEST = os.path.join(_LOG_DIR, "latest.log")
_lock = threading.Lock()
_session_started = False
_current_date = None


def _archive_latest():
    if not os.path.isfile(_LATEST) or os.path.getsize(_LATEST) == 0:
        return

    # Datum des letzten Eintrags, damit ein Crash über Nacht beim richtigen Tag landet
    date = datetime.datetime.fromtimestamp(os.path.getmtime(_LATEST)).strftime("%d-%m-%Y")
    target = os.path.join(_LOG_DIR, f"{date}.log")
    counter = 1
    while os.path.exists(target):
        target = os.path.join(_LOG_DIR, f"{date}-{counter}.log")
        counter += 1

    os.replace(_LATEST, target)


def _ensure_latest():
    global _session_started, _current_date
    today = datetime.date.today()
    with _lock:
        os.makedirs(_LOG_DIR, exist_ok=True)
        if not _session_started or today != _current_date:
            _archive_latest()
            _session_started = True
            _current_date = today


def create_logger(type):
    # Logger erstellen
    logger = logging.getLogger(type)
    logger.setLevel(logging.DEBUG)

    return logger

def create(type):
    logger = create_logger(type)

    # Funktion zum Loggen mit Farben
    def log(message, level="NORMAL"):
        color = {
            "CRITICAL": LogColors.CRITICAL,
            "SUCCESS": LogColors.SUCCESS,
            "ERROR": LogColors.ERROR,
            "SYSTEM": LogColors.SYSTEM,
            "INFO": LogColors.INFO,
            "USER_ACTION": LogColors.USER_ACTION,
            "NORMAL": LogColors.NORMAL,
            "DEBUG": LogColors.DEBUG
        }.get(level, LogColors.NORMAL)

        # DEBUG-Meldungen lassen sich mit LOG_DEBUG=false in der .env abschalten
        if level == "DEBUG" and os.getenv("LOG_DEBUG", "true").lower() in ("0", "false", "no", "off"):
            return

        # close and clear the handler list (otherwise every log call leaves a file open)
        for handler in logger.handlers:
            handler.close()
        logger.handlers.clear()

        _ensure_latest()

        # Festlegen des Formats für den Logger
        file_handler = logging.FileHandler(_LATEST, encoding="utf-8")
        console_handler = logging.StreamHandler()
        if level == "NORMAL":
            file_handler.setFormatter(logging.Formatter(f"[%(asctime)s] [{type}] %(message)s", datefmt='%H:%M:%S'))
            console_handler.setFormatter(logging.Formatter(f"{color}[%(asctime)s] [{type}] %(message)s", datefmt='%H:%M:%S'))
        else:
            file_handler.setFormatter(logging.Formatter(f"[%(asctime)s] [{type}/{level}] %(message)s", datefmt='%H:%M:%S'))
            console_handler.setFormatter(logging.Formatter(f"{color}[%(asctime)s] [{type}/{level}] %(message)s", datefmt='%H:%M:%S'))
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

        # Log-Nachricht senden
        getattr(logger, level.lower(), logger.info)(message)

        for listener in listeners:
            try:
                listener(type, level, message)
            except Exception:
                pass

    return log
