"""Configuration for the LLM Council."""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root regardless of working directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

IS_DESKTOP = os.getenv("LLM_COUNCIL_DESKTOP") == "1"

API_HOST = os.getenv("LLM_COUNCIL_HOST", "127.0.0.1")
API_PORT = int(os.getenv("LLM_COUNCIL_PORT", "8001"))


def _default_app_data_dir() -> Path:
    """Resolve the per-user application data directory."""
    if IS_DESKTOP:
        if sys.platform == "darwin":
            return Path.home() / "Library" / "Application Support" / "llm-council"
        if sys.platform == "win32":
            appdata = os.getenv("APPDATA")
            if appdata:
                return Path(appdata) / "llm-council"
        # Linux and other desktop platforms
        return Path.home() / ".local" / "share" / "llm-council"
    return PROJECT_ROOT / "data"


APP_DATA_DIR = Path(os.getenv("LLM_COUNCIL_DATA_DIR", str(_default_app_data_dir())))
DATA_DIR = str(APP_DATA_DIR / "conversations")
SETTINGS_PATH = APP_DATA_DIR / "settings.json"

def _resolve_static_dir() -> Path:
    """Resolve the frontend static directory for web and bundled desktop builds."""
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "backend" / "static"
    return Path(__file__).resolve().parent / "static"


# Directory containing the built frontend (populated before desktop builds)
STATIC_DIR = _resolve_static_dir()


def get_openrouter_api_key() -> str | None:
    """Resolve API key from settings file first, then environment."""
    from .settings import load_settings

    settings = load_settings()
    api_key = settings.get("api_key")
    if api_key:
        return api_key
    return os.getenv("OPENROUTER_API_KEY")


# Council members - list of OpenRouter model identifiers
COUNCIL_MODELS = [
    "openai/gpt-5.1",
    "google/gemini-2.5-pro",
    "anthropic/claude-sonnet-4.5",
    "x-ai/grok-4.3",
]

# Chairman model - synthesizes final response
CHAIRMAN_MODEL = "google/gemini-2.5-pro"

# OpenRouter API endpoint
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
