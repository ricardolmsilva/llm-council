#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

echo "Building frontend..."
npm run build:frontend

echo "Copying frontend assets into backend/static..."
node scripts/copy-static.js

echo "Installing PyInstaller if needed..."
uv pip install pyinstaller >/dev/null

echo "Building Python sidecar..."
uv run pyinstaller --clean --noconfirm scripts/llm-council-api.spec

TARGET_TRIPLE="$(rustc --print host-tuple)"
EXT=""
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" || "$OSTYPE" == "cygwin" ]]; then
  EXT=".exe"
fi

SIDEcar_SRC="$ROOT_DIR/dist/llm-council-api${EXT}"
SIDEcar_DEST="$ROOT_DIR/src-tauri/llm-council-api-${TARGET_TRIPLE}${EXT}"

if [[ ! -f "$SIDEcar_SRC" ]]; then
  echo "Sidecar binary not found at $SIDEcar_SRC"
  exit 1
fi

cp "$SIDEcar_SRC" "$SIDEcar_DEST"
chmod +x "$SIDEcar_DEST"
echo "Sidecar ready at $SIDEcar_DEST"
