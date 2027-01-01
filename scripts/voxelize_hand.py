"""Right hand model -> label volume, 0.6 mm, in the viewer's hand space (x = body's left, y = up, z = front). work/labels_hand.npz: index into parts.json, 65535 outside, 65534 generic soft tissue."""
import json, numpy as np, trimesh, pathlib
from scipy import ndimage as ni
from voxelize import inside
R = pathlib.Path(__file__).resolve().parent.parent; H = .6; LO = np.array([-84., -152., -51.]); N = np.array([216, 347, 244]); HI = LO + N * H   # top edge 56.2, just under the wrist cut
ORDER = ["Hand muscles", "Muscles", "Tendons", "Wrist", "Arteries", "Veins"]
if __name__ == "__main__":
    P = [p for p in json.load(open(R / "data/parts.json"))["parts"] if p["region"] == "hand_right"]; print(sorted({(p["system"], p["group"]) for p in P})); G = {}
    for s in ("skin", "skeleton", "muscles", "vessels"): g = next(iter(trimesh.load(R / f"work/glb_raw/hand_right_{s}.glb", process=False).geometry.values())); G[s] = (np.array(g.vertices, float), np.array(g.faces), np.round(g.vertex_attributes["_PART"][:, 0]).astype(int))
    L = np.full(N, 65535, np.uint16); thin = []
    def put(p, val):
        V, F, i = G[p["system"]]; m, a = inside(V, F[i[F[:, 0]] == p["index"]], H, LO, HI)
        if m is None or not m.any(): thin.append(p["name"]); return
        L[tuple(slice(a[k], a[k] + m.shape[k]) for k in range(3))][m] = val
    for p in P:
        if p["system"] == "skin": put(p, 65534)
    w = L != 65535; print("skin itself %.0f cm3" % (w.sum() * H ** 3 / 1000)); w[:, -1] = ni.binary_fill_holes(ni.binary_closing(w[:, -1], iterations=2)); pad = np.pad(w, 1); lab, _ = ni.label(~pad); body = (lab != lab[0, 0, 0])[1:-1, 1:-1, 1:-1]; L[body] = 65534; print("inside skin %.0f cm3" % (body.sum() * H ** 3 / 1000))
    rank = dict(muscles=0, skeleton=2, vessels=1)
    for p in sorted((p for p in P if p["system"] != "skin"), key=lambda p: (rank[p["system"]], -np.prod(np.array(p["max"]) - p["min"]))): put(p, p["index"])
    np.savez_compressed(R / "work/labels_hand.npz", L=L, lo=LO, h=H); print(L.shape, "too thin:", thin, "outside skin but labelled: %.1f cm3" % (((L < 65534) & ~body).sum() * H ** 3 / 1000))
