#!/bin/bash
set -e
OUT_DIR="${LBT_OUTPUT_DIR:-/tmp/output}"
mkdir -p "${OUT_DIR}"
python3 /solution/render.py /tmp/output/design.json /data/bridge_template.json "${OUT_DIR}/rendering.svg"
