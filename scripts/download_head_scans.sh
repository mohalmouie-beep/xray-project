#!/usr/bin/env bash
# Head scans, courtesy of the U.S. National Library of Medicine (Visible Human Project). Head slices only.
# ratiu_ct (115 MB), ratiu_t2 (53 MB): Additional-Head-Images. vhm_ct: Visible Human Male, head (about 55 MB).
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p raw/ratiu_ct raw/ratiu_t2 raw/vhm_ct
V=https://data.lhncbc.nlm.nih.gov/public/Visible-Human; A=$V/Additional-Head-Images/MR_CT_DICOM
{ for i in $(seq -f %03g 1 463); do echo "$A/CAT/J.$i.gz raw/ratiu_ct/J.$i.gz"; done
  for i in $(seq -f %03g 1 229); do echo "$A/MRI/T2_512/I.$i.gz raw/ratiu_t2/I.$i.gz"; done
  for i in $(seq 1006 1250); do echo "$V/Male-Images/PNG_format/radiological/frozenCT/cvm${i}f.png raw/vhm_ct/$i.png"; done; } |
xargs -P 6 -L1 sh -c '[ -s "$1" ] || { curl -fsSL --retry 4 -o "$1.part" "$0" && mv "$1.part" "$1"; } || echo "FAILED $0"'
for d in ratiu_ct ratiu_t2 vhm_ct; do echo "$d $(ls raw/$d | wc -l) files, $(du -sh raw/$d | cut -f1)"; done
find raw/ratiu_ct raw/ratiu_t2 -name '*.gz' -print0 | xargs -0 -n 50 -P 4 gzip -t && echo gzip ok
