#!/usr/bin/env bash
# Requests at most the first 1 KB of each source page in BRIEF.md section 4.
# Prints: HTTP status, final URL after redirects (or the curl error).
urls=(
  "https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html"
  "https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html"
  "https://datadryad.org/dataset/doi:10.5061/dryad.38s74"
  "https://www.nlm.nih.gov/research/visible/visible_human.html"
  "https://data.lhncbc.nlm.nih.gov/public/Visible-Human/index.html"
  "https://viterbi-web.usc.edu/~jbarbic/hand-mri-dataset/index.html"
  "https://nist.mni.mcgill.ca/?p=904"
)
[ $# -gt 0 ] && urls=("$@")
for u in "${urls[@]}"; do
  out=$(curl -sSL -r 0-1023 -o /dev/null -m 40 -w '%{http_code} %{url_effective}' "$u" 2>&1 | tr '\n' ' ')
  echo "$out"
done
