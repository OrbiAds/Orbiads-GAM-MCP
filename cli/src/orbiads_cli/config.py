"""Configuration manager — secure storage in ~/.orbiads/config.json."""

import json
import os
import platform
import tempfile
from pathlib import Path

CONFIG_DIR = Path.home() / ".orbiads"
CONFIG_FILE = CONFIG_DIR / "config.json"

# The OrbiAds backend is served directly via Cloud Run (no custom API subdomain
# exists). This URL is the canonical public endpoint — already disclosed in the
# frontend bundle (PUBLIC_API_URL env var). It is not a secret.
# Override at runtime with ORBIADS_API_URL (env var, wins over the saved value) or
# `orbiads config set --api-url` (saved). See ``api_url()``.
DEFAULT_API_URL = "https://gam-native-backend-754225819371.europe-west1.run.app"
DEFAULT_FIREBASE_API_KEY = "AIzaSyAr2J5-a6GjIStBSOoIKB48DzSr0K-wHiQ"
DEFAULT_FIREBASE_REFERER = "https://orbiads.com/"
DEFAULT_OUTPUT = "table"

_IS_WINDOWS = platform.system() == "Windows"


def api_url(cfg: dict | None) -> str:
    """Backend URL to call: ORBIADS_API_URL, else the saved value, else the default."""
    return os.environ.get("ORBIADS_API_URL") or (cfg or {}).get("apiUrl") or DEFAULT_API_URL


def load() -> dict | None:
    """Load config from ~/.orbiads/config.json. Returns None if missing."""
    if not CONFIG_FILE.exists():
        return None
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def save(config: dict) -> None:
    """Save config atomically with secure permissions (dir 700, file 600).

    The file holds a refresh token: it is written to a new 0600 file that then replaces the
    old one, so loose permissions never survive and an interruption never truncates it.
    """
    CONFIG_DIR.mkdir(mode=0o700, exist_ok=True)
    if not _IS_WINDOWS:
        CONFIG_DIR.chmod(0o700)
    fd, tmp = tempfile.mkstemp(dir=CONFIG_DIR, prefix=".config-")  # created 0600
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
        os.replace(tmp, CONFIG_FILE)
    except BaseException:
        os.unlink(tmp)
        raise


def get_token() -> str | None:
    """Shortcut: load config and return the token, or None."""
    cfg = load()
    return cfg.get("token") if cfg else None


def set_token(token: str, refresh_token: str) -> None:
    """Update token and refreshToken in config, creating defaults if needed."""
    cfg = load() or {
        "apiUrl": DEFAULT_API_URL,
        "defaultOutput": DEFAULT_OUTPUT,
    }
    cfg["token"] = token
    cfg["refreshToken"] = refresh_token
    save(cfg)


def has_token() -> bool:
    """Check if a valid token exists in config."""
    cfg = load()
    return cfg is not None and bool(cfg.get("token"))


def clear() -> None:
    """Delete config file (not the directory)."""
    if CONFIG_FILE.exists():
        CONFIG_FILE.unlink()
