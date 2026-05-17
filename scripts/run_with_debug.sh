#!/usr/bin/env bash
# Terminal 1: run this, wait for "Uvicorn running", then F5 -> "FastAPI: attach"
set -e
cd "$(dirname "$0")/.."
source .venv/bin/activate
export PYTHONPATH="$(pwd)"
exec python -m debugpy --listen 5678 -m uvicorn app.main:app --host 127.0.0.1 --port 8000
