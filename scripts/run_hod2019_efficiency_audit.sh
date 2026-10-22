#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

MAPPING_XLSX="${HOD2019_MAPPING_XLSX:-/mnt/d/hodo/Disposicion Correcta Hodoscopios.xlsx}"
MEIGA_JSON="${MEIGA_HODO_JSON:-/mnt/d/hodo/meiga/build/Applications/G4HodoscopeSimulator/output.json}"
RESPONSE_SUMMARY="${HOD2019_RESPONSE_SUMMARY:-outputs/hod2019_response_calibration/hod2019_response_calibration_summary.json}"
OUTPUT_DIR="${HOD2019_EFFICIENCY_AUDIT_OUTPUT:-outputs/hod2019_efficiency_audit}"

args=(
  --config configs/hod2019_response.yaml
  --mapping-xlsx "$MAPPING_XLSX"
  --output-dir "$OUTPUT_DIR"
)

if [[ -f "$MEIGA_JSON" ]]; then
  args+=(--meiga-json "$MEIGA_JSON")
fi

if [[ -f "$RESPONSE_SUMMARY" ]]; then
  args+=(--response-summary "$RESPONSE_SUMMARY")
fi

if [[ -n "${HOD2019_EVENTS_CSV:-}" ]]; then
  args+=(--experimental-events-csv "$HOD2019_EVENTS_CSV")
fi

python scripts/audit_hod2019_efficiency.py "${args[@]}"
