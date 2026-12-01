#!/bin/sh
# Rifreskon të dhënat nga KRPP dhe rindërton projektet në aplikacion (nuk bën push).
# Përdorim: sh tools/update_data.sh [viti_nga] [viti_deri]
set -e; D=$(mktemp -d); cd "$(dirname "$0")/.."
for y in $(seq ${1:-2018} ${2:-$(date +%Y)}); do
  curl -sSfL -m 300 -o "$D/$y.jsonl.gz" "https://data.open-contracting.org/en/publication/115/download?name=$y.jsonl.gz" || echo "kalova $y (ende pa të dhëna)"
done
python3 -I tools/extract_krpp.py "$D" data/krpp_prishtina.json && python3 -I tools/build_projects.py && python3 -I tools/build_capital.py && python3 -I tools/link_payments.py && python3 -I tools/link_mujore.py && python3 -I tools/group_projects.py && python3 -I tools/link_zka.py
