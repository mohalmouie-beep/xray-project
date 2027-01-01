#!/usr/bin/env bash
# BodyParts3D 3.0 (same archive, CC BY 4.0). Supplies face/chewing muscles missing from 4.0.
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p raw/bp3d_old; cd raw/bp3d_old
base=https://dbarchive.biosciencedbc.jp/data/bodyparts3d/20110915
for f in parts_list_e.txt composite_parts.txt conventional_part_of.txt BodyParts3D_3.0_obj_99.zip; do
  curl -fsSL --retry 5 --retry-delay 3 -C - -o "$f" "$base/$f"; done
python3 -I -m zipfile -t BodyParts3D_3.0_obj_99.zip; sha256sum *; ls -l
