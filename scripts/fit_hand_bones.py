"""Fit every bone of the right-hand model to the hand MRI on its own (turn, move, scale), because the fingers are posed differently.
Scan mm here: X = -slice/2, Y = -row/2, Z = -column/2, the same axes as the model (x = body's left, y = up, z = palm side for this hand).
The scan is a RIGHT hand (dataset photo of subject 1; thumb on the high-slice side, palm on the low-column side).
-> data/fit/hand_mri_bones.json"""
import json, sys, numpy as np, trimesh
from multiprocessing import Pool
from scipy import ndimage as ni
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
import pathlib; R = pathlib.Path(__file__).resolve().parent.parent
J = json.load(open(R / "data/parts.json"))["parts"]; A = np.minimum(np.load(R / "work/hand_mri.npz")["a"], 450).astype(np.float32) / 450
g = next(iter(trimesh.load(R / "work/glb_raw/hand_right_skeleton.glb", process=False).geometry.values())); pid = np.round(g.vertex_attributes["_PART"][:, 0]).astype(int)
B = {}
for p in J:
    if p["region"] == "hand_right" and p["system"] == "skeleton":
        f = g.faces[pid[g.faces[:, 0]] == p["index"]]; m = trimesh.Trimesh(g.vertices, f, process=True); m.remove_unreferenced_vertices(); B[p["name"].lower().replace("right ", "").replace(" bone", "")] = m
mm = lambda r, s, c: np.array([-s, -r, -c]) / 2.0
# joint centres read from the scan: row, slice, column
S = dict(index=[(165, 185, 262), (294, 200, 262), (377, 197, 242), (423, 189, 235), (452, 185, 230)], middle=[(160, 165, 268), (290, 153, 265), (377, 147, 243), (426, 139, 233), (468, 128, 226)],
         ring=[(155, 143, 265), (267, 120, 255), (350, 111, 237), (403, 99, 230), (446, 93, 226)], little=[(150, 125, 255), (253, 93, 243), (319, 75, 228), (354, 65, 224), (386, 58, 222)], thumb=[(156, 210, 240), (245, 243, 226), (298, 263, 230), (342, 284, 232)])
def joint(a, b):
    ta, tb = cKDTree(a.vertices), cKDTree(b.vertices); da, db = tb.query(a.vertices)[0], ta.query(b.vertices)[0]; return (a.vertices[da < da.min() + 2].mean(0) + b.vertices[db < db.min() + 2].mean(0)) / 2
ORD = dict(thumb=("first", ["trapezium"]), index=("second", ["trapezoid"]), middle=("third", ["capitate"]), ring=("fourth", ["hamate"]), little=("fifth", ["hamate"]))
def init():
    T = {}
    for f, (o, c) in ORD.items():
        ch = [f"{o} metacarpal"] + [f"{k} phalanx of {f}{'' if f == 'thumb' else ' finger'}" for k in (("proximal", "distal") if f == "thumb" else ("proximal", "middle", "distal"))]; M = [B[c[0]]] + [B[n] for n in ch]; jt = [joint(M[i], M[i + 1]) for i in range(len(ch))]; sc = 1.
        last = B[ch[-1]].vertices; d = last - jt[-1]; jt.append(jt[-1] + d[np.argmax((d ** 2).sum(1))])
        for i, n in enumerate(ch):
            P, D = jt[i], jt[i + 1]; p, q = mm(*S[f][i]), mm(*S[f][i + 1]); u, v = (D - P) / np.linalg.norm(D - P), (q - p) / np.linalg.norm(q - p)
            if i < len(ch) - 1: sc = np.linalg.norm(q - p) / np.linalg.norm(D - P)
            w = np.cross(u, v); s = np.linalg.norm(w); rot = Ro.from_rotvec(w / max(s, 1e-9) * np.arctan2(s, u @ v)); T[n] = (P, p, rot.as_matrix(), sc)
    return T
PROX = ("scaphoid", "lunate", "triquetral", "pisiform", "radius", "ulna", "inner wrist row")
def samples(m, n=1400):
    """points on the surface plus how far inside the marrow and outside probes may go there"""
    pts, fi = trimesh.sample.sample_surface(m, n, seed=3); N = m.face_normals[fi]; depth = np.full(len(pts), 9.)
    try: depth = np.abs(trimesh.proximity.thickness(m, pts, normals=N, exterior=False))
    except Exception: pass
    depth[~np.isfinite(depth) | (depth < .5)] = 9; return pts, N, np.minimum(depth * .45, 2.6)
IM = {s: ni.gaussian_filter(A, s * 2) for s in (.8, .35)}
# the wrist sticks out of the gel and the coil, so it gets dark there: even out the brightness for the wrist bones only
C = A[:, :200]; E0 = np.clip(C / (ni.gaussian_filter(C * (C > .06), 16) / np.maximum(ni.gaussian_filter((C > .06).astype(np.float32), 16), .05) + .06) * .55, 0, 1); IW = {s: ni.gaussian_filter(E0, s * 2) for s in (.8, .35)}
def val(P, s, w=False): return ni.map_coordinates((IW if w else IM)[s], [-P[:, 0] * 2, -P[:, 1] * 2, -P[:, 2] * 2], order=1, mode="nearest")
def place(x, P, o, rot0, c0): return ((P - o) * np.exp([x[6], x[6], x[6]])) @ (Ro.from_rotvec(x[3:6]).as_matrix() @ rot0).T + c0 + x[:3]
def fit(a):
    name, pts, N, dep, o, c0, rot0, lim = a
    wr = name in PROX
    def score(x, s):
        r = (Ro.from_rotvec(x[3:6]).as_matrix() @ rot0).T; q = place(x, pts, o, rot0, c0); n = N @ r; i, c, e = val(q - n * dep[:, None], s, wr), val(q - n * .6, s, wr), val(q + n * 1.3, s, wr); return i.mean() - c.mean() + .45 * (np.minimum(e, .8).mean() - c.mean())
    L = np.array([lim[0]] * 3 + [lim[1]] * 3 + [lim[2]]); best = None; rng = np.random.default_rng(1); st = [np.zeros(7)] + [rng.uniform(-.6, .6, 7) * L for _ in range(13)]
    cost = lambda x, s: -score(x, s) + .03 * ((x / L) ** 2).sum() + 5 * (np.maximum(np.abs(x / L) - 1.6, 0) ** 2).sum()
    c = []
    for z in st:
        r = minimize(cost, z, args=(.8,), method="Powell", options=dict(maxfev=450, xtol=1e-2, ftol=1e-3)); c.append((r.fun, r.x))
    c.sort(key=lambda t: t[0]); r = min((minimize(cost, x, args=(.35,), method="Powell", options=dict(maxfev=900, xtol=2e-3, ftol=1e-5)) for _, x in c[:3]), key=lambda r: r.fun); return name, r.x, score(np.zeros(7), .35), score(r.x, .35), sum(np.linalg.norm(x[:3] - r.x[:3]) < 1 for _, x in c)
def to44(x, o, rot0, c0): M = np.eye(4); r = Ro.from_rotvec(x[3:6]).as_matrix() @ rot0; M[:3, :3] = r * np.exp(x[6]); M[:3, 3] = c0 + x[:3] - M[:3, :3] @ o; return M
def job(n, m, M0, lim):
    s0 = np.cbrt(np.linalg.det(M0[:3, :3])); rot0 = M0[:3, :3] / s0; o = m.vertices.mean(0); q = m.copy(); P, N, d = samples(q); return n, (P - o) * s0 + o, N, d, o, M0[:3, :3] @ o + M0[:3, 3], rot0, lim
def run(pool, jobs, M0):
    out = {}
    for n, x, a, b, k in pool.imap_unordered(fit, jobs):
        j = next(j for j in jobs if j[0] == n); s0 = np.cbrt(np.linalg.det(M0[n][:3, :3])); M = to44(x, j[4], j[6], j[5]); S0 = np.eye(4); S0[:3, :3] *= s0; S0[:3, 3] = j[4] * (1 - s0); out[n] = M @ S0
        print(f"{n:36s} score {a:.3f} -> {b:.3f}  moved {np.linalg.norm(x[:3]):4.1f} mm  turned {np.degrees(np.linalg.norm(x[3:6])):4.1f} deg  scale {s0 * np.exp(x[6]):.3f}  agreeing starts {k}/14", flush=True)
    return out
if __name__ == "__main__":
    M0 = {}
    for n, (P, p, r, s) in init().items(): M = np.eye(4); M[:3, :3] = r * s; M[:3, 3] = p - M[:3, :3] @ P; M0[n] = M
    if "--only" in sys.argv:   # refit one finger bone, keep the rest
        n = sys.argv[sys.argv.index("--only") + 1]; f = R / "data/fit/hand_mri_bones.json"; D = json.load(open(f))
        with Pool(1) as pool: D["model_to_scan"][n] = run(pool, [job(n, B[n], M0[n], (2, .2, .07))], M0)[n].tolist()
        json.dump(D, open(f, "w"), indent=1); raise SystemExit
    with Pool(4) as pool:
        OUT = R / "data/fit/hand_mri_bones.json"
        if "--wrist" in sys.argv: F = {n: np.array(M) for n, M in json.load(open(OUT))["model_to_scan"].items() if n in M0}   # keep the fingers and palm
        else: F = run(pool, [job(n, B[n], M0[n], (4, .2, .07)) for n in M0], M0)
        # wrist as one block, started from where the fitted metacarpal bases put it, then each bone by itself
        car = [n for n in B if n not in M0 and n not in ("radius", "ulna")]; src = []; dst = []
        for f, (o, c) in ORD.items():
            a, b = B[c[0]], B[f"{o} metacarpal"]; v = joint(a, b); src.append(v); dst.append(F[f"{o} metacarpal"][:3, :3] @ v + F[f"{o} metacarpal"][:3, 3])
        src, dst = np.array(src), np.array(dst); a, b = src - src.mean(0), dst - dst.mean(0); U, D, V = np.linalg.svd(a.T @ b); E = np.diag([1, 1, np.sign(np.linalg.det(V.T @ U.T))]); r = V.T @ E @ U.T; s = float(np.median([np.cbrt(np.linalg.det(F[f"{o} metacarpal"][:3, :3])) for o, _ in ORD.values()]));   # wrist size follows the palm bones
        K = np.eye(4); K[:3, :3] = r * s; K[:3, 3] = dst.mean(0) - K[:3, :3] @ src.mean(0); print("wrist start: scale %.3f" % s)
        dist = [n for n in car if n not in PROX]; near = [n for n in car if n in PROX]   # without the forearm
        def block(name, names, K, lim): return run(pool, [job(name, trimesh.util.concatenate([B[n] for n in names]), K, lim)], {name: K})[name]
        # the row next to the palm first, then the row behind it, then the forearm: each starts from the one before
        W = block("outer wrist row", dist, K, (1.5, .1, .03)); F |= run(pool, [job(n, B[n], W, (1.2, .1, .04)) for n in dist], {n: W for n in dist})
        W = block("inner wrist row", near, W, (2, .2, .03))
        F |= run(pool, [job(n, B[n], W, (1.5, .1, .04)) for n in near] + [job(n, B[n], W, (2.5, .2, .04)) for n in ("radius", "ulna")], {n: W for n in near + ["radius", "ulna"]})
    json.dump({"space": __doc__, "model_to_scan": {n: M.tolist() for n, M in F.items()}}, open(R / "data/fit/hand_mri_bones.json", "w"), indent=1)
