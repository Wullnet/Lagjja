#!/bin/sh
# Shton buxhetin e vitit të ardhshëm në aplikacion.
# Përdorim: sh tools/update_budget.sh 2028 "https://prishtina.rks-gov.net/wp-content/uploads/.../Buxheti-2028.xlsx" "Buxheti 2028 i Komunës (...)"
# Lidhjen e Excel-it e gjen te prishtina.rks-gov.net/buxheti/ (zakonisht publikohet në shtator–tetor).
set -e; cd "$(dirname "$0")/.."
Y="$1"; URL="$2"; SRC="${3:-Buxheti $1 i Komunës së Prishtinës}"
curl -sSfL -m 120 -o "data/buxheti_$Y.xlsx" "$URL"
python3 -I tools/extract_budget.py "$Y" "data/buxheti_$Y.xlsx" "$SRC"
