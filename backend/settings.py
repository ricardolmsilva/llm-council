"""Persistent settings storage for the desktop app."""

import json
import os
from pathlib import Path
from typing import Any, Dict

from .config import APP_DATA_DIR, SETTINGS_PATH


def ensure_app_data_dir() -> None:
    """Ensure the application data directory exists."""
    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_settings() -> Dict[str, Any]:
    """Load settings from disk."""
    if not SETTINGS_PATH.exists():
        return {}

    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_settings(settings: Dict[str, Any]) -> None:
    """Persist settings to disk."""
    ensure_app_data_dir()
    with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)

    # Restrict permissions on Unix-like systems
    if os.name != "nt":
        os.chmod(SETTINGS_PATH, 0o600)


def get_api_key_configured() -> bool:
    """Return True if an API key is stored in settings."""
    settings = load_settings()
    api_key = settings.get("api_key")
    return bool(api_key and api_key.strip())


def save_api_key(api_key: str) -> None:
    """Save the OpenRouter API key."""
    settings = load_settings()
    settings["api_key"] = api_key.strip()
    save_settings(settings)


def clear_api_key() -> None:
    """Remove the stored API key."""
    settings = load_settings()
    settings.pop("api_key", None)
    save_settings(settings)
