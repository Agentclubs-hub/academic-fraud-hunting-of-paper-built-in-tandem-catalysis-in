#!/usr/bin/env bash
# Reproduce Task #2 audit. Requires python3 with openpyxl, numpy, scipy.
# PMC's link is behind a reCAPTCHA; the identical-named ESM is served by Springer.
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd); W=${1:-work}; R=${2:-results}; mkdir -p "$W" "$R"
URL='https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-70329-y/MediaObjects/41467_2026_70329_MOESM3_ESM.xlsx'
[ -f "$W/MOESM3.xlsx" ] || curl -sSL -A 'Mozilla/5.0' -o "$W/MOESM3.xlsx" "$URL"
sha256sum "$W/MOESM3.xlsx"   # expected 44a4b15bad63770d7b163a09fd39ed569f7099dfde042897157063eda8c7c92b
python3 -P "$S/inventory.py" "$W/MOESM3.xlsx" > "$R/inventory.txt"
python3 -P "$S/colcounts.py" "$W/MOESM3.xlsx" "$R/numeric_counts_per_column.json"
python3 -P "$S/dump54.py" "$W/MOESM3.xlsx" "$W/sf54.csv"
python3 -P "$S/audit_sf54.py" "$W/sf54.csv" "$R/sf54_audit.json" > /dev/null
python3 -P "$S/workbook_controls.py" "$W/MOESM3.xlsx" "$R/workbook_controls.json" > "$R/workbook_controls.txt"
python3 -P "$S/seed_search.py" "$W/sf54.csv" 100000 > "$R/seed_search.txt"
