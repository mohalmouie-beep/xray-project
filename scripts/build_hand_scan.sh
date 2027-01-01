#!/bin/sh
# Hand scan, after the models and head volumes exist. Needs raw/usc_hand/subject01.pose07.zip (USC form, downloaded by the user). About 5 minutes.
set -e; cd "$(dirname "$0")/.."
python3 scripts/build_hand_volume.py; python3 scripts/voxelize_hand.py
[ -f data/fit/hand_mri_bones.json ] || python3 scripts/fit_hand_bones.py   # saved fit is reused
python3 scripts/align_hand_mri.py; python3 scripts/export_hand_volumes.py; python3 scripts/test_hand_volumes.py; python3 scripts/hand_sheet.py
