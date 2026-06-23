#!/bin/bash
# Naive baseline: all members at minimum non-zero area
OUT_DIR="${LBT_OUTPUT_DIR:-/tmp/output}"
mkdir -p "${OUT_DIR}"
cat > "${OUT_DIR}/design.json" << 'EOF'
{"B0":500,"B1":500,"B2":500,"B3":500,"B4":500,"T0":500,"T1":500,"T2":500,"T3":500,"T4":500,"V0":500,"V1":500,"V2":500,"V3":500,"V4":500,"V5":500,"D0":500,"D1":500,"D2":500,"D3":500,"D4":500,"D5":500,"D6":500,"D7":500,"D8":500,"D9":500}
EOF
