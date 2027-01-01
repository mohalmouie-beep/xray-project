"""Index every OBJ in the BodyParts3D archives -> work/inventory.json
(file, release, FMA id, name, bounds, face count)."""
import json, pathlib, re, zipfile
import numpy as np
R = pathlib.Path(__file__).resolve().parent.parent; out = {}
V3 = dict(l.rstrip("\n").split("\t")[:2] for l in open(R / "raw/bp3d_old/parts_list_e.txt") if "\t" in l)
for rel, zp in (("4.0", "raw/bp3d/isa_BP3D_4.0_obj_99.zip"), ("4.0", "raw/bp3d/partof_BP3D_4.0_obj_99.zip"), ("3.0", "raw/bp3d_old/BodyParts3D_3.0_obj_99.zip")):
    if not (R / zp).exists(): print("missing", zp); continue
    z = zipfile.ZipFile(R / zp)
    for n in z.namelist():
        if not n.endswith(".obj"): continue
        t = z.read(n).decode("utf8", "ignore"); h = t[:2500]
        g = lambda k: (re.search(rf"#[ \t]*{k}[ \t]*:[ \t]*(.*)", h) or [None, ""])[1].strip()
        b = [float(x) for x in re.findall(r"-?\d+\.\d+|-?\d+", g(r"Bounds\(mm\)"))]
        stem = pathlib.Path(n).stem; key = rel + ":" + stem; fma, name = g("Concept ID"), g("English name")
        if rel == "3.0":   # 3.0 files carry no header: the file name is the FMA id, names come from parts_list_e.txt
            fma, name = stem, V3.get(stem, "")
            v = np.array([l.split()[1:4] for l in t.splitlines() if l.startswith("v ")], float); b = [*v.min(0), *v.max(0)]
        out.setdefault(key, dict(zip=zp, path=n, rel=rel, fma=fma, name=name, bounds=b, faces=t.count("\nf ")))
# a few 4.0 files have no name in the header: take the most specific concept that lists the file (fewest files)
import collections, csv
con = collections.defaultdict(set); nm = {}
for t in ("isa", "partof"):
    for r in csv.reader(open(R / f"raw/bp3d/{t}_element_parts.txt"), delimiter="\t"):
        if r[0].startswith("FMA"): con[r[0]].add(r[2]); nm[r[0]] = r[1]
own = collections.defaultdict(list)
for c, fs in con.items():
    for f in fs: own[f].append((len(fs), c))
for k, v in out.items():
    if v["rel"] == "4.0" and not v["name"]:
        c = min(own[k[4:]], default=(0, ""))[1]; v["fma"] = v["fma"] or c; v["name"] = nm.get(c, ""); v["name_from_table"] = True; print("named from table:", k, v["fma"], v["name"], [round(x) for x in v["bounds"]])
(R / "work").mkdir(exist_ok=True); json.dump(out, open(R / "work/inventory.json", "w"), indent=0)
print({r: sum(v["rel"] == r for v in out.values()) for r in ("4.0", "3.0")}, "no bounds", sum(len(v["bounds"]) != 6 for v in out.values()))
