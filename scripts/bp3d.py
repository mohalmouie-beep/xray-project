"""Shared helpers: read BodyParts3D meshes. Coordinates are mm, +X = body's left, +Y = back, +Z = up."""
import functools, json, pathlib, zipfile
import numpy as np
R = pathlib.Path(__file__).resolve().parent.parent
INV = json.load(open(R / "work/inventory.json"))
@functools.lru_cache(None)
def _zip(p): return zipfile.ZipFile(R / p)
@functools.lru_cache(4000)
def load(key):
    """key '4.0:FJ3289' -> (vertices Nx3, faces Mx3)"""
    e = INV[key]; V, F = [], []
    for l in _zip(e["zip"]).read(e["path"]).decode("utf8", "ignore").splitlines():
        if l.startswith("v "): V.append(l.split()[1:4])
        elif l.startswith("f "):
            q = [int(t.split("/")[0]) - 1 for t in l.split()[1:]]
            F += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
    return np.array(V, float), np.array(F, int)
