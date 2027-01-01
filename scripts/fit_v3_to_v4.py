"""Affine that carries BodyParts3D 3.0 head into 4.0 coordinates, from meshes that are the same in both
releases (same vertex count and faces, so vertices match one to one). Saves work/v3_to_v4.json."""
import json, collections, numpy as np
from bp3d import INV, R, load
by = collections.defaultdict(dict)
for k, v in INV.items(): by[v["fma"]].setdefault(v["rel"], k)
res = {}
for reg, test in (("head", lambda b: b[2] > 1420),):
    P = []
    for f, d in by.items():
        if len(d) < 2 or not test(INV[d["4.0"]]["bounds"]): continue
        (a, fa), (b, fb) = load(d["4.0"]), load(d["3.0"])
        if a.shape != b.shape or fa.shape != fb.shape or (fa != fb).any(): continue
        P.append((INV[d["4.0"]]["name"], b, a))
    keep = P
    for it in range(4):
        X = np.vstack([b[:: max(1, len(b) // 300)] for _, b, _ in keep]); Y = np.vstack([a[:: max(1, len(a) // 300)] for _, _, a in keep])
        M = np.linalg.lstsq(np.c_[X, np.ones(len(X))], Y, rcond=None)[0].T
        e = {n: np.linalg.norm(b @ M[:, :3].T + M[:, 3] - a, axis=1) for n, b, a in P}
        med = np.median([x.mean() for x in e.values()]); keep = [p for p in P if e[p[0]].mean() < max(4 * med, .3)]
    U, s, Vt = np.linalg.svd(M[:, :3])
    bones = [x.mean() for n, x in e.items() if any(w in n.lower() for w in ("bone", "maxilla", "mandible", "tooth", "phalanx"))]
    print(f"{reg}: {len(P)} identical meshes, {len(keep)} used; scales {s.round(4)}; median mean-error {med:.3f} mm; bones mean {np.mean(bones):.3f} max {np.max(bones):.3f}")
    print("   worst:", sorted(((round(float(x.mean()), 2), n) for n, x in e.items()), reverse=True)[:6])
    # independent check on every part present in both releases, including remeshed ones: bounding boxes
    d = []
    for f, q in by.items():
        if len(q) == 2 and test(INV[q["4.0"]]["bounds"]):
            b = load(q["3.0"])[0] @ M[:, :3].T + M[:, 3]; d.append((float(np.abs(np.r_[b.min(0), b.max(0)] - INV[q["4.0"]]["bounds"]).max()), INV[q["4.0"]]["name"]))
    d.sort(reverse=True); print(f"   bounds check on {len(d)} shared parts: median {np.median([x[0] for x in d]):.2f} mm; over 2 mm:", [(round(x, 1), n) for x, n in d if x > 2])
    res[reg] = dict(matrix=M.tolist(), median_error_mm=float(med), bones_max_error_mm=float(np.max(bones)))
json.dump(res, open(R / "work/v3_to_v4.json", "w"), indent=1)
