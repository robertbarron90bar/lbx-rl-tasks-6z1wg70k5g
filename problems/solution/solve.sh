#!/bin/bash
set -e
OUT_DIR="${LBT_OUTPUT_DIR:-/tmp/output}"
mkdir -p "${OUT_DIR}"
python3 /solution/optimize.py "${OUT_DIR}/design.json"
