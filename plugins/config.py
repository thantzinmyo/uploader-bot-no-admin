import os
from os import environ
import logging

logging.basicConfig(
    format='%(name)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('log.txt'), logging.StreamHandler()],
    level=logging.INFO,
)


def _read_session_file(path: str) -> str:
    try:
        if path and os.path.exists(path):
            return open(path, 'r', encoding='utf-8', errors='ignore').read().strip()
    except Exception:
        pass
    return ''


class Config(object):

    BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
    API_ID = int(os.environ.get("API_ID", "0") or "0")
    API_HASH = os.environ.get("API_HASH", "")

    DOWNLOAD_LOCATION = "./DOWNLOADS"

    # Limits
    TG_MAX_FILE_SIZE = int(os.environ.get("TG_MAX_FILE_SIZE", "2194304000") or "2194304000")  # ~2GB
    FREE_USER_MAX_FILE_SIZE = int(os.environ.get("FREE_USER_MAX_FILE_SIZE", str(TG_MAX_FILE_SIZE)) or str(TG_MAX_FILE_SIZE))
    PREMIUM_MAX_FILE_SIZE = int(os.environ.get("PREMIUM_MAX_FILE_SIZE", str(4 * 1024 * 1024 * 1024)) or str(4 * 1024 * 1024 * 1024))  # 4GB

    # Backward compat
    MAX_FILE_SIZE = TG_MAX_FILE_SIZE

    CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", 128))
    DEF_THUMB_NAIL_VID_S = os.environ.get("DEF_THUMB_NAIL_VID_S", "https://placehold.it/90x90")
    HTTP_PROXY = os.environ.get("HTTP_PROXY", "")

    OUO_IO_API_KEY = ""
    MAX_MESSAGE_LENGTH = 4096
    PROCESS_MAX_TIMEOUT = 3600
    DEF_WATER_MARK_FILE = "@UploaderXNTBot"

    ADMIN = set(int(x) for x in environ.get("ADMIN", "").split() if x.isdigit())
    BANNED_USERS = set(int(x) for x in environ.get("BANNED_USERS", "").split() if x.isdigit())

    # Premium allowlist (in addition to OWNER)
    PREMIUM_USERS = set(int(x) for x in environ.get("PREMIUM_USERS", "").split() if x.isdigit())

    DATABASE_URL = os.environ.get("DATABASE_URL", "")

    LOG_CHANNEL = int(os.environ.get("LOG_CHANNEL", "0") or "0")
    LOGGER = logging
    OWNER_ID = int(os.environ.get("OWNER_ID", "0") or "0")
    SESSION_NAME = "UploaderXNTBot"
    UPDATES_CHANNEL = os.environ.get("UPDATES_CHANNEL", "")

    TG_MIN_FILE_SIZE = 2194304000
    BOT_USERNAME = os.environ.get("BOT_USERNAME", "")
    ADL_BOT_RQ = {}

    # User session for >2GB uploads
    SESSION_FILE = os.environ.get('SESSION_FILE', './user_session.txt')
    USER_SESSION_STRING = (os.environ.get('USER_SESSION_STRING', '') or os.environ.get('SESSION_STR','') or '').strip() or _read_session_file(SESSION_FILE)

    # Dump channel to stage large files (must include BOTH bot + premium user account)
    DUMP_CHANNEL = os.environ.get('DUMP_CHANNEL', '').strip()  # numeric id or @username

    # Set False off else True
    TRUE_OR_FALSE = os.environ.get("TRUE_OR_FALSE", "").lower() == "true"

    # Shortlink settings
    SHORT_DOMAIN = environ.get("SHORT_DOMAIN", "")
    SHORT_API = environ.get("SHORT_API", "")

    # Verification video link
    VERIFICATION = os.environ.get("VERIFICATION", "")
