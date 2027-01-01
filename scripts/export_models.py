"""work/selection.json -> work/glb_raw/<region>_<system>.glb (one mesh, part index per vertex) + data/parts.json.
Model space: millimetres, +X = body's left, +Y = up, +Z = front (three.js friendly).
 x = X, y = Z_bp - oz, z = -(Y_bp - oy). Origins per region are in parts.json so everything can be put back."""
import json, re, struct, collections, os
import numpy as np, trimesh, fast_simplification
from multiprocessing import Pool
from bp3d import INV, R, load
SEL = json.load(open(R / "work/selection.json")); M34 = json.load(open(R / "work/v3_to_v4.json"))
ORIGIN = dict(head=[0, -70, 1520], hand_left=None, hand_right=None)   # BP3D mm; hands: centre of the capitate
CUT = dict(head=(2, 1395, 1), hand_left=(2, 850, -1), hand_right=(2, 850, -1))
MAXF = collections.defaultdict(lambda: 6000, {"skeleton": 16000, "brain": 7000, "vessels": 3000, "eyes": 3500, "muscles": 7000, "skin": 40000})
FMA2V3 = {v["fma"]: k for k, v in INV.items() if v["rel"] == "3.0"}
def read_obj(p):
    V = [l.split()[1:4] for l in open(p) if l.startswith("v ")]; F = [[int(t.split("/")[0]) - 1 for t in l.split()[1:4]] for l in open(p) if l.startswith("f ")]
    return np.array(V, float), np.array(F, int)
def hand_fit():
    """3.0 -> 4.0 for the hands from matching bone bounding boxes."""
    o = {}
    for s in ("hand_left", "hand_right"):
        X, Y = [], []
        for e in SEL:
            if e["region"] == s and e["tissue"] == "bone" and e["fma"] in FMA2V3 and INV[e["key"]]["bounds"][5] < 830:
                X += np.reshape(INV[FMA2V3[e["fma"]]]["bounds"], (2, 3)).tolist(); Y += np.reshape(INV[e["key"]]["bounds"], (2, 3)).tolist()
        X, Y = np.array(X), np.array(Y); M = np.linalg.lstsq(np.c_[X, np.ones(len(X))], Y, rcond=None)[0].T
        r = np.abs(X @ M[:, :3].T + M[:, 3] - Y); print(s, "3.0->4.0 from", len(X) // 2, "bones, box error mean %.2f max %.2f mm" % (r.mean(), r.max())); o[s] = M
    return o
HF = hand_fit()
def clip(V, F, ax, at, sgn):
    m = trimesh.Trimesh(V, F, process=False); n = np.zeros(3); n[ax] = sgn; p = np.zeros(3); p[ax] = at
    if (V[:, ax] * sgn > at * sgn).all(): return V, F
    m = trimesh.intersections.slice_mesh_plane(m, n, p); return np.array(m.vertices), np.array(m.faces)
def one(i):
    e = SEL[i]; src = "4.0 (99% reduced)"; V, F = load(e["key"])
    if e["matrix"]: M = np.array(M34["head"]["matrix"]); V = V @ M[:, :3].T + M[:, 3]; src = "3.0 (99% reduced), moved to 4.0 space"
    p = R / f"raw/bp3d_fine/{e['fma']}.obj"
    if e["region"] != "head" and p.exists():
        v, f = read_obj(p); M = HF[e["region"]]; v = v @ M[:, :3].T + M[:, 3]; B = np.array(INV[e["key"]]["bounds"])
        d = np.abs(np.r_[v.min(0), v.max(0)] - B).max()
        if d < 1.5: V, F, src = v, f, "3.0 (95% reduced), moved to 4.0 space"
        else: src += f"; finer mesh rejected, {d:.1f} mm off"
    m = trimesh.Trimesh(V, F, process=True); m.merge_vertices(merge_norm=True, merge_tex=True); m.update_faces(m.nondegenerate_faces()); m.update_faces(m.unique_faces())
    if m.volume < 0: m.invert()
    V, F = np.array(m.vertices), np.array(m.faces); n0 = len(F); cap = MAXF[e["system"]] * (2 if e["group"] in ("Skull", "White matter") else 1)
    if e["system"] == "skin": V, F = clip(V, F, *CUT[e["region"]])
    if e["system"] == "skin" and e["region"] != "head": V, F = clip(V, F, 0, 190 if e["side"] == "left" else -190, 1 if e["side"] == "left" else -1)
    if len(F) > cap:
        v, f = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), target_count=cap, agg=3); V, F = np.array(v, float), np.array(f, int)
    if e["system"] != "skin": V, F = clip(V, F, *CUT[e["region"]])
    if len(F) < 4: return i, None, None, src, n0
    m = trimesh.Trimesh(V, F, process=True); m.remove_unreferenced_vertices(); return i, np.array(m.vertices), np.array(m.faces), src, n0
def glb(path, P, N, I, F):
    b = [P.astype("<f4").tobytes(), N.astype("<f4").tobytes(), I.astype("<u2").tobytes(), F.astype("<u4").tobytes()]; b = [x + b"\0" * (-len(x) % 4) for x in b]; off = np.r_[0, np.cumsum([len(x) for x in b])]
    # _PART is a 2-component ushort: part index, tendon weight 0..255
    j = dict(asset=dict(version="2.0", generator="anatomy-mirror", copyright="BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International"), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=path.stem)],
        meshes=[dict(primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, _PART=2), indices=3)])], buffers=[dict(byteLength=int(off[-1]))],
        bufferViews=[dict(buffer=0, byteOffset=int(off[k]), byteLength=len(b[k]), target=34963 if k == 3 else 34962) for k in range(4)],
        accessors=[dict(bufferView=0, componentType=5126, count=len(P), type="VEC3", min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=1, componentType=5126, count=len(N), type="VEC3"), dict(bufferView=2, componentType=5123, count=len(I), type="VEC2"), dict(bufferView=3, componentType=5125, count=F.size, type="SCALAR")])
    t = json.dumps(j, ensure_ascii=False).encode(); t += b" " * (-len(t) % 4); B = b"".join(b)
    path.write_bytes(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(t) + 8 + len(B)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(B), 0x004E4942) + B)
def swap(n): return re.sub(r"\b(left|right)\b", lambda m: {"left": "right", "right": "left"}[m[0].lower()], n, flags=re.I)
if __name__ == "__main__":
    with Pool(4) as p: res = p.map(one, range(len(SEL)), chunksize=8)
    for s in ("hand_left", "hand_right"):
        c = next(r for r in res if SEL[r[0]]["region"] == s and "capitate" in SEL[r[0]]["name"].lower()); ORIGIN[s] = [round(float(x), 2) for x in (c[1].min(0) + c[1].max(0)) / 2]
    G = collections.defaultdict(list); parts = []; fixed = []
    for i, V, F, src, n0 in res:
        e = SEL[i]
        if V is None: print("dropped (outside region)", e["region"], e["name"]); continue
        nm, sn = e["name"], None; m = re.search(r"\b(left|right)\b", nm, re.I)
        if m and e["side"] in ("left", "right") and m[1].lower() != e["side"]: sn = nm; nm = swap(nm); nm = nm[0].upper() + nm[1:]; fixed.append((e["region"], sn, "->", nm))
        o = np.array(ORIGIN[e["region"]]); W = V - o; W = np.c_[W[:, 0], W[:, 2], -W[:, 1]]   # proper rotation, no mirroring
        idx = len(parts); N = trimesh.Trimesh(W, F, process=False).vertex_normals
        # The source has no separate tendon meshes. Forearm muscles are tendon from the wrist down, so blend by height above the
        # capitate (fully tendon at +12 mm, fully muscle at +42 mm). An approximation of the muscle-tendon junction.
        T = np.zeros(len(W)) if e["tissue"] != "muscle+tendon" or "pronator" in nm.lower() else np.clip((42 - W[:, 1]) / 30, 0, 1) * 255
        G[f"{e['region']}_{e['system']}"].append((W, N, np.c_[np.full(len(W), idx), T.round()], F))
        parts.append(dict(index=idx, fma=e["fma"], name=nm, region=e["region"], system=e["system"], group=e["group"], side=e["side"], tissue=e["tissue"], colour=e["colour"], parent_fma=e["parent_fma"], parent=e["parent"], source_file=e["key"].split(":")[1], source=src, triangles=len(F), min=W.min(0).round(2).tolist(), max=W.max(0).round(2).tolist(), **({"source_name": sn} if sn else {})))
    print("renamed because the source label contradicts the position:", *fixed, sep="\n  ")
    ids = {n.lower(): f for f, n in __import__("select_parts_names").names().items()}
    for p in parts:
        if "source_name" in p: p["source_fma"] = p["fma"]; p["fma"] = ids.get(p["name"].lower(), p["fma"])
    O = R / "work/glb_raw"; O.mkdir(exist_ok=True); (R / "data").mkdir(exist_ok=True); files = {}
    for g, L in G.items():
        off = np.r_[0, np.cumsum([len(x[0]) for x in L])]; P, N, I = (np.concatenate([x[k] for x in L]) for k in range(3)); F = np.concatenate([x[3] + off[k] for k, x in enumerate(L)])
        glb(O / f"{g}.glb", P, N, I, F); files[g] = dict(parts=len(L), vertices=len(P), triangles=len(F)); print(g, files[g])
    json.dump(dict(credit="BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International", units="mm", axes="+X body's left, +Y up, +Z front", origin_bp3d_mm=ORIGIN, files=files, parts=parts), open(R / "data/parts.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print("sources:", collections.Counter(p["source"].split(";")[0] for p in parts), "rejected fine:", [p["name"] + p["source"][-12:] for p in parts if "rejected" in p["source"]])
