import os

try:  # optional .env support
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def _int(name, default=0):
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        raise RuntimeError(f"Environment variable {name} must be an integer, got {raw!r}")


def _bool(name, default=False):
    raw = os.environ.get(name, "").strip().lower()
    if not raw:
        return default
    return raw in ("1", "true", "yes", "on")


def _int_list(name):
    raw = os.environ.get(name, "").replace(",", " ").split()
    out = []
    for item in raw:
        try:
            out.append(int(item))
        except ValueError:
            raise RuntimeError(f"Environment variable {name} has a non-integer id: {item!r}")
    return out


API_ID = _int("API_ID")
API_HASH = os.environ.get("API_HASH", "").strip()
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
MONGO_URL = os.environ.get("MONGO_URL", "").strip()
OWNER_ID = _int("OWNER_ID")

_missing = [
    name
    for name, value in (
        ("API_ID", API_ID),
        ("API_HASH", API_HASH),
        ("BOT_TOKEN", BOT_TOKEN),
        ("MONGO_URL", MONGO_URL),
        ("OWNER_ID", OWNER_ID),
    )
    if not value
]
if _missing:
    raise RuntimeError("Missing required environment variables: " + ", ".join(_missing))

# Space or comma separated. The owner is always a sudo user.
SUDO_USERS = list(dict.fromkeys([OWNER_ID] + _int_list("SUDO_USERS")))

# Force-subscribe channel (-100...). 0 disables force-subscribe.
CHANNEL_ID = _int("CHANNEL_ID")
# Optional channels for admin logs. 0 disables them. Tokens/passwords are never logged.
PREMIUM_LOGS = _int("PREMIUM_LOGS")
LOG_CHANNEL = _int("LOG_CHANNEL")

# Only non-premium users are blocked from extraction when this is true.
PREMIUM_REQUIRED = _bool("PREMIUM_REQUIRED", True)
# /eval and /sh give remote code execution to the OWNER. Off unless you turn it on.
ENABLE_SHELL = _bool("ENABLE_SHELL", False)

# Public client constants used by the target apps (override via env if they rotate).
PW_CLIENT_SECRET = os.environ.get("PW_CLIENT_SECRET", "KjPXuAVfC5xbmgreETNMaL7z")
BCOV_POLICY = os.environ.get(
    "BCOV_POLICY",
    "BCpkADawqM1474MvKwYlMRZNBPoqkJY-UWm7zE1U769d5r5kqTjG0v8L-THXuVZtdIQJpfMPB37L_VJQxTKeNeLO2Eac_yMywEgyV9GjFDQ2LTiT4FEiHhKAUvdbx9ku6fGnQKSMB8J5uIDd",
)
