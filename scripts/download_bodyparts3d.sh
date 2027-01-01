#!/usr/bin/env bash
# BodyParts3D 4.0 (CC BY 4.0). Resumable; files land in raw/bp3d (git-ignored).
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p raw/bp3d; cd raw/bp3d
base=https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST
files=(isa_parts_list_e.txt isa_element_parts.txt isa_inclusion_relation_list.txt
       partof_parts_list_e.txt partof_element_parts.txt partof_inclusion_relation_list.txt
       isa_BP3D_4.0_obj_99.zip partof_BP3D_4.0_obj_99.zip)
printf '%s\n' "${files[@]}" | xargs -P 4 -I{} curl -fsSL --retry 5 --retry-delay 3 -C - -o {} "$base/{}"
for z in *.zip; do python3 -I -m zipfile -t "$z"; done
sha256sum * ; ls -l
