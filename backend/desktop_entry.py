"""Desktop sidecar entry point for the PyInstaller bundle."""

import os
import sys

# Ensure the bundled backend package is importable
if getattr(sys, "frozen", False):
    from pathlib import Path
    bundle_dir = Path(sys._MEIPASS)
    if str(bundle_dir) not in sys.path:
        sys.path.insert(0, str(bundle_dir))

os.environ.setdefault("LLM_COUNCIL_DESKTOP", "1")
os.environ.setdefault("LLM_COUNCIL_HOST", "127.0.0.1")
os.environ.setdefault("LLM_COUNCIL_PORT", "8001")

if __name__ == "__main__":
    import uvicorn
    from backend.config import API_HOST, API_PORT

    uvicorn.run(
        "backend.main:app",
        host=API_HOST,
        port=API_PORT,
        log_level="info",
    )
