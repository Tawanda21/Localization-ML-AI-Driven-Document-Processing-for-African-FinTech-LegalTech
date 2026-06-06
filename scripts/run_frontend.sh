#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ -x ".venv-frontend/Scripts/python.exe" ]]; then
  PYTHON_BIN=".venv-frontend/Scripts/python.exe"
elif [[ -x ".venv-frontend/bin/python" ]]; then
  PYTHON_BIN=".venv-frontend/bin/python"
else
  echo "Missing .venv-frontend. Run ./scripts/setup_frontend_env.sh first."
  exit 1
fi

PORT="${1:-8501}"
HOST="${2:-0.0.0.0}"

"$PYTHON_BIN" -m streamlit run frontend/streamlit_app.py --server.port "$PORT" --server.address "$HOST"
