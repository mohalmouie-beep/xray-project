#!/usr/bin/env bash
# Rebuild every model file from the raw downloads. Needs: pip install -r scripts/requirements.txt ; npm install
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/download_bodyparts3d.sh; scripts/download_bodyparts3d_v3.sh
python3 scripts/inventory.py; python3 scripts/fit_v3_to_v4.py; python3 scripts/fetch_fine_hands.py
python3 scripts/select_parts.py; python3 scripts/export_models.py; npm run models; python3 scripts/coverage_report.py
