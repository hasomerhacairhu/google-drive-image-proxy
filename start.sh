#!/usr/bin/env bash
# Minimal start wrapper used by containers or platforms
set -euo pipefail

: "Ensure required env vars are present"
: ${GCP_SA_JSON:?GCP_SA_JSON must be set}
: ${PORT:=80}

exec uvicorn src.app.main:app --host 0.0.0.0 --port "$PORT"
