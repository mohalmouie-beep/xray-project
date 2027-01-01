#!/usr/bin/env bash
# Rebuild the aligned head scans from the raw downloads (after build_all_models.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/download_head_scans.sh; python3 scripts/build_volumes.py
python3 scripts/voxelize.py 1; python3 scripts/voxelize.py .75

cp data/fit/*_affine.tfm data/fit/ratiu_t2_to_ct.tfm work/   # saved overall fits; the landmarks are measured in this frame
python3 scripts/align_head.py vhm_ct --reuse-affine
python3 scripts/align_head.py ratiu_ct --reuse-affine
python3 scripts/align_mri.py --chain-only
python3 scripts/export_volumes.py labels ct_vhm ct_ratiu mri_t2 index
python3 scripts/test_volumes.py
