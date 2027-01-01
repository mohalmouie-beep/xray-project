"""Search the BodyParts3D tables by name. Usage: coverage_probe.py regex [regex...]"""
import csv, re, sys, collections, pathlib
R = pathlib.Path(__file__).resolve().parent.parent / "raw/bp3d"
parts = collections.defaultdict(lambda: [None, set()])
for t in ("isa", "partof"):
    for row in csv.reader(open(R / f"{t}_element_parts.txt"), delimiter="\t"):
        if row[0].startswith("FMA"):
            parts[row[0]][0] = row[1]; parts[row[0]][1].add(row[2])
for rx in sys.argv[1:]:
    hits = sorted((v[0], k, len(v[1])) for k, v in parts.items() if re.search(rx, v[0], re.I))
    print(f"\n### {rx}: {len(hits)}")
    print("; ".join(f"{n} [{k}:{c}]" for n, k, c in hits[:70]))
