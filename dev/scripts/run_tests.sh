#!/usr/bin/env bash
set -euo pipefail
if [ ! -f .venv/bin/activate ]; then
  echo "Virtualenv not found. Create one first: python -m venv .venv"
  exit 1
fi
source .venv/bin/activate
pytest -q
