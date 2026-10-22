#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

CONFIG="${1:-configs/hod2019_response.yaml}"
OUTPUT_ROOT="${2:-outputs/hod2019_response_calibration}"

python scripts/analyze_hod2019_charge_response.py \
  --config "$CONFIG" \
  --condition all \
  --output-dir "$OUTPUT_ROOT"
