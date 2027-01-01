"""Head meshes -> label volume in BP3D mm (LPS). work/labels_<mm>.npz: part index per voxel (uint16), 65535 = outside, 65534 = generic soft tissue.
Inside test: ray parity along x, y and z with majority vote, so small holes in a mesh don't leak.
usage: voxelize.py [voxel_mm]"""
import json, sys, numpy as np, numba as nb
from bp3d import INV, R, load
LO = np.array([-92., -214., 1392.]); HI = np.array([92., 34., 1652.])
@nb.njit(cache=True)
def parity(V, F, lo, h, nx, ny, nz):
    """crossings along z for an nx*ny grid of rays; returns inside mask [x,y,z]"""
    d = np.zeros((nx, ny, nz + 1), np.int8)
    for t in range(F.shape[0]):
        a, b, c = V[F[t, 0]], V[F[t, 1]], V[F[t, 2]]
        x0 = max(int(np.ceil((min(a[0], b[0], c[0]) - lo[0]) / h)), 0); x1 = min(int(np.floor((max(a[0], b[0], c[0]) - lo[0]) / h)), nx - 1)
        y0 = max(int(np.ceil((min(a[1], b[1], c[1]) - lo[1]) / h)), 0); y1 = min(int(np.floor((max(a[1], b[1], c[1]) - lo[1]) / h)), ny - 1)
        D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(D) < 1e-12: continue
        for i in range(x0, x1 + 1):
            for j in range(y0, y1 + 1):
                px = lo[0] + i * h; py = lo[1] + j * h
                u = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / D; v = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / D
                if u < 0 or v < 0 or u + v > 1: continue
                k = int(np.ceil((u * a[2] + v * b[2] + (1 - u - v) * c[2] - lo[2]) / h)); k = min(max(k, 0), nz); d[i, j, k] ^= 1
    o = np.zeros((nx, ny, nz), np.bool_)
    for i in range(nx):
        for j in range(ny):
            s = 0
            for k in range(nz):
                s ^= d[i, j, k]; o[i, j, k] = s == 1
    return o
def inside(V, F, h, lo=LO, hi=HI):
    """(mask, start index) cropped to the mesh bounds, on the global grid; tiny offset avoids rays through vertices"""
    n = np.round((hi - lo) / h).astype(int); a = np.clip(np.floor((V.min(0) - lo) / h).astype(int) - 1, 0, n); b = np.clip(np.ceil((V.max(0) - lo) / h).astype(int) + 2, 0, n)
    if (b <= a).any(): return None, a
    o = lo + a * h + np.array([.00131, .00217, .00173]); s = b - a; m = np.zeros(s, np.int8)
    for p in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        W = np.ascontiguousarray(V[:, p]); r = parity(W, F, o[list(p)], h, *[int(s[q]) for q in p]); m += np.transpose(r, np.argsort(p))
    return m >= 2, a
def order(p):
    """later wins where meshes overlap: big soft shapes first, then bone, then small structures"""
    g = {"Facial muscles": 1, "Neck and throat": 2, "Chewing muscles": 3, "Tongue": 3, "Salivary glands": 3, "White matter": 4, "Cerebral cortex": 5, "Cerebellum and brainstem": 6, "Ventricles": 8, "Deep brain": 7, "Coverings": 8, "Cartilage": 9, "Skull": 10, "Upper spine": 10, "Gums": 9, "Teeth": 12, "Eye muscles": 11, "Eyelid and tear system": 11, "Orbital nerves": 12, "Optic nerve": 12, "Eyeball": 13, "Arteries": 14}
    return g.get(p["group"], 5), -float(np.prod(np.array(p["max"]) - p["min"]))
if __name__ == "__main__":
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0; J = json.load(open(R / "data/parts.json")); M = np.array(json.load(open(R / "work/v3_to_v4.json"))["head"]["matrix"])
    n = np.round((HI - LO) / h).astype(int); L = np.full(n, 65535, np.uint16); key = {(v["rel"], k.split(":")[1]): k for k, v in INV.items()}; empty = []
    def geo(p):
        rel = "3.0" if p["source"].startswith("3.0") else "4.0"; V, F = load(key[(rel, p["source_file"])]); return (V @ M[:, :3].T + M[:, 3] if rel == "3.0" else V), F
    def put(p, val):
        m, a = inside(*geo(p), h)
        if m is None or not m.any(): empty.append(p["name"]); return
        s = tuple(slice(a[i], a[i] + m.shape[i]) for i in range(3)); L[s][m] = val
    head = [p for p in J["parts"] if p["region"] == "head"]
    for p in head:
        if p["system"] == "skin": put(p, 65534)
    # the source skin is a thin shell with eye openings: everything the outside air can't reach through a closed shell is body
    from scipy import ndimage as ni
    shell = np.pad(L != 65535, 12); r = int(round(8 / h))
    for p in head:   # bones and eyes help to plug the openings
        if p["group"] in ("Skull", "Eyeball", "Upper spine", "Neck and throat"):
            m, a = inside(*geo(p), h)
            if m is not None: shell[tuple(slice(12 + a[i], 12 + a[i] + m.shape[i]) for i in range(3))] |= m
    wall = ni.distance_transform_edt(ni.distance_transform_edt(~shell) <= r) > r   # closing by r
    wall[:, :, :12] = wall[:, :, 12:13]   # the neck is open at the bottom: extend it downwards
    lab, k = ni.label(~wall); air = lab == lab[0, 0, -1]; body = ~air[12:-12, 12:-12, 12:-12]; L[body] = 65534
    for z in range(L.shape[2]): L[:, :, z][ni.binary_fill_holes(L[:, :, z] != 65535) & (L[:, :, z] == 65535)] = 65534
    print("inside skin: %.0f cm3" % ((L == 65534).sum() * h ** 3 / 1000))
    for p in sorted((p for p in head if p["system"] != "skin"), key=order): put(p, p["index"])
    np.savez_compressed(R / f"work/labels_{h:g}.npz", L=L, lo=LO, h=h); print(L.shape, "too thin for a voxel:", empty)
