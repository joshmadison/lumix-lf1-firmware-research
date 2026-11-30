#!/usr/bin/env bash
# run_all.sh — regression runner for all project test modules.
# Usage: PYTHON=/path/to/python bash tests/run_all.sh
set -eu
cd "$(dirname "$0")/.."
exec "${PYTHON:-python3}" -I tests/run_all.py "$@"
