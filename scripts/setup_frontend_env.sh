#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python -m venv .venv-frontend

if [[ -x ".venv-frontend/Scripts/python.exe" ]]; then
  PYTHON_BIN=".venv-frontend/Scripts/python.exe"
else
  PYTHON_BIN=".venv-frontend/bin/python"
fi

"$PYTHON_BIN" -m pip install --upgrade pip
"$PYTHON_BIN" -m pip install -r requirements-frontend.txt

echo "Frontend environment ready: $PYTHON_BIN"
