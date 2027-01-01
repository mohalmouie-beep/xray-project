"""Checks on the exported files themselves: orientation, left/right, scan against model."""
import gzip, json, numpy as np, pathlib
from scipy import ndimage as ni
R = pathlib.Path(__file__).resolve().parent.parent; I = json.load(open(R / "public/volumes/volumes.json")); P = json.load(open(R / "public/parts.json"))["parts"]; n = I["size"]; o = np.array(I["first_voxel_centre_mm"]); h = I["voxel_mm"]
V = {k: np.frombuffer(gzip.decompress((R / "public/volumes" / v["file"]).read_bytes()), "<u2" if v["type"] == "uint16" else np.uint8).reshape(n[::-1]) for k, v in I["volumes"].items()}
cen = lambda p: (np.array(p["min"]) + p["max"]) / 2; bad = []
def ok(t, c): print("ok  " if c else "FAIL", t); c or bad.append(t)
L = V["labels"]; worst = 0
for p in P:
    if p["region"] != "head" or p["system"] == "skin" or p["group"] in ("Arteries", "Orbital nerves", "Cerebral cortex", "White matter", "Ventricles"): continue
    q = np.argwhere(L == p["index"])
    if len(q) < 60: continue
    q = q[o[1] + q[:, 1] * h > -125]   # meshes are trimmed 125 mm below the origin, the volume starts 3 mm lower
    lo, hi = o + q.min(0)[::-1] * h, o + q.max(0)[::-1] * h; worst = max(worst, float(max((np.array(p["min"]) - lo).max(), (hi - p["max"]).max())))
ok(f"label voxels stay inside their mesh bounds (worst {worst:.2f} mm)", worst < 1)
for side, s in (("left", 1), ("right", -1)):
    e = [p for p in P if p["name"].lower() == f"{side} vitreous body"][0]; c = cen(e); ok(f"{side} eye is on the {side} (+x = left) and in front", c[0] * s > 15 and c[2] > 50)
    k = tuple(np.round((c - o) / h).astype(int)[::-1]); ok(f"label at {side} eye centre is the vitreous body", L[k] == e["index"])
    b = V["mri_t2"][k[0] - 14:k[0] + 15, k[1] - 14:k[1] + 15, k[2] - 14:k[2] + 15]; q = np.argwhere(b > .75 * b.max()).mean(0) - 14; ok(f"MRI bright {side} eye is {np.linalg.norm(q) * h:.1f} mm from the model eye", np.linalg.norm(q) * h < 4)
bone = np.isin(L, [p["index"] for p in P if p["group"] == "Skull" and "andible" not in p["name"] and "yoid" not in p["name"]]); top = slice(int((30 - o[1]) / h), None)
for k in ("ct_vhm", "ct_ratiu"):
    a = V[k][:, top] > 153; b = bone[:, top]; fill = lambda m: np.stack([ni.binary_fill_holes(ni.binary_closing(x, iterations=4)) for x in np.swapaxes(m, 0, 1)], 1); e = lambda m: m & ~ni.binary_erosion(m)
    d = ni.distance_transform_edt(~e(fill(a)))[e(fill(b))] * h; ok(f"{k}: braincase surface to model, median {np.median(d):.1f} mm, 95% within {np.percentile(d, 95):.1f} mm", np.median(d) < 1.5 and np.percentile(d, 95) < 4)
raise SystemExit(f"{len(bad)} failed" if bad else 0)
