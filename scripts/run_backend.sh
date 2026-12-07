#!/usr/bin/env bash
# Starts the FastAPI backend with auto-reload for local development.
set -euo pipefail
cd "$(dirname "$0")/.."
exec .venv/bin/uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
